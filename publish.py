#!/usr/bin/env python3
"""Publish approved episodes, and clean up afterwards. Run by .github/workflows/publish.yml and cleanup.yml.

Usage: python3 publish.py ep02 [ep03 ...] [--when now|"YYYY-MM-DD HH:mm"] [--video-dir DIR]
           upload, schedule on every routed network, report to Telegram
       python3 publish.py --cleanup
           delete bucket files whose last post went out RETENTION_DAYS ago

Routes: PUBLISH_ROUTES says which publisher posts each network, e.g. "facebook=buffer,youtube=upload-post"
(default: facebook, instagram and tiktok through Buffer). A network left out is not posted. YouTube needs upload-post.

Needs SUPABASE_URL, SUPABASE_SERVICE_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, plus per publisher in use:
  buffer       BUFFER_API_KEY (scopes: posts:write, account:read, assets:write, assets:read). Optional:
               BUFFER_ORGANIZATION_ID (when the key sees several organizations), BUFFER_CHANNEL_IDS (comma separated,
               when an organization has several channels per network).
  upload-post  UPLOAD_POST_API_KEY, UPLOAD_POST_USER (profile name, default "default"). Optional: FACEBOOK_PAGE_ID,
               YOUTUBE_PRIVACY (public, unlisted or private; default public), TIKTOK_AIGC and YOUTUBE_SYNTHETIC
               (true/false, default false: the AI-content labels), STORIES (false = no Instagram / Facebook Stories).

When to post:
  no --when   the recommended slot per network from schedule.json: next free slot, weekends skipped, one post per
              network per day, counting what state/schedule.json already holds. Several episodes are placed in turn.
  --when now  post immediately (Buffer shareNow; Upload-Post async upload, polled until it is done). A network with a
              "now_windows" entry in schedule.json (YouTube) posts now only inside that window; outside it, it is
              scheduled for the window's next free slot. Upload-Post's shared YouTube quota resets at midnight Pacific
              (4 PM Manila, 3 PM in US summer time) and is often used up by the morning.
  --when T    that time, Manila time (the schedule.json timezone), on every routed network.
Explicit times and "now" ignore the other rules: they are scheduled anyway and the confirmation says which rule they break.

Flow: the mp4 (and, for YouTube on Upload-Post, epNN-thumbnail.jpg from the same folder) goes to the public Supabase
bucket. Buffer downloads it from that URL as an asset; Upload-Post takes the URL in each request. Then one post per
network is created with its own text (posts.py). The bucket copy is kept until RETENTION_DAYS after the last scheduled
post, so either publisher can still read it at post time, then cleanup deletes it.

State is episodes/epNN/published.json (posts, delete_after) and state/schedule.json (booked slots), committed by the
workflow. A network that already has a post is skipped, whichever publisher made it, so an approve sent twice, a rerun
after a partial failure, or a rerun after the routes change never posts twice.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import build
import poll
import posts
import schedule

ROOT = Path(__file__).resolve().parent
BUCKET = "ddd-videos"
RETENTION_DAYS = 3  # counted from the last scheduled post, never from approval
NOW = "now"
PUBLISHERS = ("buffer", "upload-post")
STORY_SERVICES = ("instagram", "facebook")  # TikTok has no Story option in Upload-Post; YouTube ended Stories in 2023
STORY_DELAY = timedelta(minutes=10)  # a scheduled Story follows its Reel
DEFAULT_ROUTES = "facebook=buffer,instagram=buffer,tiktok=buffer"
BUFFER_SERVICES = ("facebook", "instagram", "tiktok")
YOUTUBE_PRIVACY = ("public", "unlisted", "private")
SERIES_PREFIX = re.compile(r"(AI Dad Hack|Dad Lesson) #\d+:")  # never cut inside it
TITLE_BREAKS = (re.compile(r", so\b|[.?] |: "), re.compile(r", "))  # best first; a "." or "?" stays on the title
UPLOAD_POST_API = "https://api.upload-post.com/api"
UPLOAD_POST_DONE = ("completed", "failed")  # final job states; pending/queued/processing/retryable keep polling
NOTIFICATION_ONLY = {("instagram", "profile"), ("facebook", "group")}  # Buffer rejects automatic publishing here
POST_METADATA = {
    "facebook": "metadata: { facebook: { type: reel } }",
    "instagram": "metadata: { instagram: { type: reel, shouldShareToFeed: true } }",
    "tiktok": "",
}
BUFFER_API = "https://api.buffer.com"
BUFFER_UPLOADS = "https://uploads.buffer.com/uploads/url"
ASSET_POLL_SECONDS = (5, 10, 20, 40, 60, 60, 60, 60)  # Buffer asks for a doubling wait, capped at 60 s
EPISODE_ID = re.compile(r"^ep\d{2,}$")


def http(method, url, headers, body=None, timeout=60):
    """-> (status, bytes). Errors name the host and status only: headers carry the API keys."""
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    host = urllib.parse.urlparse(url).netloc
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", "replace")[:200]
        raise RuntimeError(f"{method} {host}: HTTP {err.code} {detail}") from None
    except (urllib.error.URLError, TimeoutError) as err:
        raise RuntimeError(f"{method} {host}: {type(err).__name__}") from None


def now():
    return datetime.now(timezone.utc).replace(microsecond=0)


def gql_string(value):
    return json.dumps(value, ensure_ascii=False)  # a JSON string is a valid GraphQL string literal


# --- Routes and config ------------------------------------------------------------------------------------------

class ConfigError(ValueError):
    """A message safe to show the user in Telegram."""


def parse_routes(text):
    """'facebook=buffer,youtube=upload-post' -> {network: publisher}, in schedule.PLATFORMS order."""
    routes = {}
    for entry in (part.strip() for part in text.split(",")):
        if not entry:
            continue
        network, sep, publisher = (piece.strip() for piece in entry.partition("="))
        if not (sep and network and publisher):
            raise ConfigError(f"PUBLISH_ROUTES: {entry!r} should look like network=publisher")
        if network not in schedule.PLATFORMS:
            raise ConfigError(f"PUBLISH_ROUTES: unknown network {network!r} (use {', '.join(schedule.PLATFORMS)})")
        if publisher not in PUBLISHERS:
            raise ConfigError(f"PUBLISH_ROUTES: unknown publisher {publisher!r} (use {', '.join(PUBLISHERS)})")
        if network in routes:
            raise ConfigError(f"PUBLISH_ROUTES: {network} is routed twice")
        if network not in BUFFER_SERVICES and publisher == "buffer":
            raise ConfigError(f"PUBLISH_ROUTES: {network}=buffer is not supported; route {network} to upload-post")
        routes[network] = publisher
    if not routes:
        raise ConfigError("PUBLISH_ROUTES routes no network")
    return {network: routes[network] for network in schedule.PLATFORMS if network in routes}


NETWORK_NAMES = {"facebook": "Facebook", "instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube"}


def message_routes():
    """-> (routes, problem or None) for messages that only describe the routes (review text, auto-post notice).
    A bad PUBLISH_ROUTES falls back to the default here; publish() itself refuses it before uploading."""
    try:
        return parse_routes(os.environ.get("PUBLISH_ROUTES", "").strip() or DEFAULT_ROUTES), None
    except ConfigError as err:
        return parse_routes(DEFAULT_ROUTES), str(err)


def network_list(routes):
    """'Facebook, Instagram, TikTok and YouTube'."""
    names = [NETWORK_NAMES[network] for network in routes]
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def env_flag(name):
    value = os.environ.get(name, "").strip().lower()
    if value in ("", "false", "0", "no"):
        return False
    if value in ("true", "1", "yes"):
        return True
    raise ConfigError(f"{name} must be true or false")


def load_config():
    """Routes plus the settings of every publisher they use. Raises ConfigError before anything is uploaded."""
    routes = parse_routes(os.environ.get("PUBLISH_ROUTES", "").strip() or DEFAULT_ROUTES)
    used = set(routes.values())
    if "buffer" in used and not os.environ.get("BUFFER_API_KEY", "").strip():
        raise ConfigError("BUFFER_API_KEY is not set, but PUBLISH_ROUTES sends a network to buffer")
    if "upload-post" not in used:
        return {"routes": routes}
    key = os.environ.get("UPLOAD_POST_API_KEY", "").strip()
    if not key:
        raise ConfigError("UPLOAD_POST_API_KEY is not set, but PUBLISH_ROUTES sends a network to upload-post")
    privacy = os.environ.get("YOUTUBE_PRIVACY", "").strip() or "public"
    if privacy not in YOUTUBE_PRIVACY:
        raise ConfigError(f"YOUTUBE_PRIVACY must be {', '.join(YOUTUBE_PRIVACY)}")
    return {"routes": routes, "upload_post": {
        "key": key,
        "user": os.environ.get("UPLOAD_POST_USER", "").strip() or "default",
        "page_id": os.environ.get("FACEBOOK_PAGE_ID", "").strip(),
        "privacy": privacy,
        "tiktok_aigc": env_flag("TIKTOK_AIGC"),
        "youtube_synthetic": env_flag("YOUTUBE_SYNTHETIC"),
    }}


# --- Supabase storage -------------------------------------------------------------------------------------------

def storage_headers(content_type):
    key = os.environ["SUPABASE_SERVICE_KEY"]
    return {"Authorization": f"Bearer {key}", "apikey": key, "Content-Type": content_type}


def create_bucket():
    base = os.environ["SUPABASE_URL"].rstrip("/")
    body = json.dumps({"id": BUCKET, "name": BUCKET, "public": True}).encode()
    http("POST", f"{base}/storage/v1/bucket", storage_headers("application/json"), body)


def upload_file(path, object_path, content_type="video/mp4"):
    """Upload (replacing any earlier copy) and return the public URL. Creates the public bucket on first use."""
    base = os.environ["SUPABASE_URL"].rstrip("/")
    headers = {**storage_headers(content_type), "x-upsert": "true"}
    url, data = f"{base}/storage/v1/object/{BUCKET}/{object_path}", Path(path).read_bytes()
    try:
        http("POST", url, headers, data, timeout=300)
    except RuntimeError as err:
        if "NoSuchBucket" not in str(err):
            raise
        create_bucket()
        http("POST", url, headers, data, timeout=300)
    return f"{base}/storage/v1/object/public/{BUCKET}/{object_path}"


def delete_objects(object_paths):
    base = os.environ["SUPABASE_URL"].rstrip("/")
    body = json.dumps({"prefixes": list(object_paths)}).encode()
    http("DELETE", f"{base}/storage/v1/object/{BUCKET}", storage_headers("application/json"), body)


# --- Buffer -----------------------------------------------------------------------------------------------------

def buffer_headers():
    return {"Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}", "Content-Type": "application/json"}


def buffer_query(query):
    _, raw = http("POST", BUFFER_API, buffer_headers(), json.dumps({"query": query}).encode())
    body = json.loads(raw)
    if body.get("errors"):
        raise RuntimeError("buffer: " + "; ".join(error.get("message", "?") for error in body["errors"]))
    return body["data"]


def organization_id():
    configured = os.environ.get("BUFFER_ORGANIZATION_ID", "").strip()
    if configured:
        return configured
    organizations = buffer_query("query { account { organizations { id } } }")["account"]["organizations"]
    if len(organizations) != 1:
        raise RuntimeError(f"buffer: key sees {len(organizations)} organizations; set BUFFER_ORGANIZATION_ID")
    return organizations[0]["id"]


def fetch_channels(org):
    reminder = "{ defaultToReminders }"
    return buffer_query(
        f"query {{ channels(input: {{ organizationId: {gql_string(org)} }}) {{ id name service type isQueuePaused "
        f"metadata {{ ... on InstagramMetadata {reminder} ... on TiktokMetadata {reminder} }} }} }}"
    )["channels"]


def pick_channels(channels, only_ids, services=BUFFER_SERVICES):
    """-> ({service: channel}, {service: problem}): exactly one candidate channel per network is needed."""
    chosen, problems = {}, {}
    for service in services:
        found = [c for c in channels if c["service"] == service and (not only_ids or c["id"] in only_ids)]
        if len(found) == 1:
            chosen[service] = found[0]
        else:
            hint = "; set BUFFER_CHANNEL_IDS" if found else ""
            problems[service] = f"{len(found)} {service} channels in Buffer{hint}"
    return chosen, problems


def scheduling_type(channel):
    if (channel["service"], channel.get("type")) in NOTIFICATION_ONLY:
        return "notification"
    return "notification" if (channel.get("metadata") or {}).get("defaultToReminders") else "automatic"


def upload_asset(org, url, name):
    """Have Buffer download the video; wait until it is ready. -> asset id."""
    headers = {**buffer_headers(), "Prefer": "wait=60"}
    body = json.dumps({"url": url, "metadata": {"name": name, "organizationId": org}}).encode()
    _, raw = http("POST", BUFFER_UPLOADS, headers, body, timeout=90)
    asset = json.loads(raw)
    return asset["id"] if asset.get("status") == "ready" else wait_for_asset(org, asset["id"])


def wait_for_asset(org, asset_id):
    query = (
        f"query {{ assets(input: {{ organizationId: {gql_string(org)}, ids: [{gql_string(asset_id)}] }}) "
        "{ edges { node { id status } } } }"
    )
    for seconds in ASSET_POLL_SECONDS:
        time.sleep(seconds)
        edges = buffer_query(query)["assets"]["edges"]
        status = edges[0]["node"]["status"] if edges else "missing"
        if status == "ready":
            return asset_id
        if status != "processing":
            raise RuntimeError(f"buffer: asset {asset_id} is {status}")
    raise RuntimeError(f"buffer: asset {asset_id} still processing after {sum(ASSET_POLL_SECONDS)} s")


def timing(when):
    """GraphQL for when the post goes out: shareNow, or customScheduled at an exact UTC time."""
    if when == NOW:
        return "mode: shareNow"
    return f"mode: customScheduled dueAt: {gql_string(schedule.iso(when))}"


def create_post(channel, text, asset_id, when):
    """Create one reel, now (when == "now") or at the given UTC datetime. -> {"id", "dueAt"}."""
    query = (
        f"mutation {{ createPost(input: {{ text: {gql_string(text)} channelId: {gql_string(channel['id'])} "
        f"schedulingType: {scheduling_type(channel)} {timing(when)} "
        f"assets: [{{ video: {{ id: {gql_string(asset_id)} }} }}] {POST_METADATA[channel['service']]} }}) "
        "{ __typename ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }"
    )
    result = buffer_query(query)["createPost"]
    if not result.get("post"):
        raise RuntimeError(f"buffer {result['__typename']}: {result.get('message', 'no message')}")
    due = result["post"].get("dueAt") or schedule.iso(now() if when == NOW else when)
    return {"id": result["post"]["id"], "dueAt": due}


# --- Upload-Post (docs.upload-post.com/api/upload-video, /api/upload-status) -----------------------------------

def upload_post_headers(settings, content_type=None):
    headers = {"Authorization": f"Apikey {settings['key']}"}
    return {**headers, "Content-Type": content_type} if content_type else headers


def upload_post_json(raw):
    try:
        reply = json.loads(raw)
    except ValueError:
        reply = None
    if not isinstance(reply, dict):
        raise RuntimeError("upload-post: unreadable reply")
    return reply


def youtube_title(title):
    """YouTube rejects titles over 100 characters: end at the last natural break that fits, never mid-word,
    keeping the "AI Dad Hack #N:" / "Dad Lesson #N:" prefix whole. Titles that fit come back unchanged."""
    limit = posts.YOUTUBE_TITLE_LIMIT
    if len(title) <= limit:
        return title
    found = SERIES_PREFIX.match(title)
    keep = found.end() if found else 0
    for breaks in TITLE_BREAKS:
        ends = [m.start() + (m.group()[0] in ".?") for m in breaks.finditer(title, keep)]
        ends = [e for e in ends if keep < e <= limit]
        if ends:
            return title[:max(ends)]
    space = title.rfind(" ", keep + 1, limit + 1)  # no break at all: end on the last whole word
    return title[:space] if space != -1 else title[:limit]


def upload_post_fields(service, episode, settings, thumb_url):
    """The per-network fields of one Upload-Post request."""
    if service == "youtube":
        full, description = posts.youtube(episode)
        title = youtube_title(full)
        if title != full:  # the cut words still reach viewers, on the description's first line
            description = f"{full}\n\n{description}" if description else full
        fields = {"title": title, "youtube_title": title, "privacyStatus": settings["privacy"],
                  "selfDeclaredMadeForKids": False, "containsSyntheticMedia": settings["youtube_synthetic"]}
        extra = {**({"youtube_description": description} if description else {}),
                 **({"thumbnail_url": thumb_url} if thumb_url else {})}
        return {**fields, **extra}
    text = posts.platform_text(episode, service)
    if service == "tiktok":
        return {"title": text, "privacy_level": "PUBLIC_TO_EVERYONE", "post_mode": "DIRECT_POST",
                "is_aigc": settings["tiktok_aigc"]}
    if service == "instagram":
        return {"title": text, "media_type": "REELS", "share_to_feed": True}
    fields = {"facebook_description": text, "facebook_media_type": "REELS"}
    return {**fields, "facebook_page_id": settings["page_id"]} if settings["page_id"] else fields


def story_fields(service, episode, settings):
    """Stories show no caption, so the text is only the title Upload-Post keeps in its history."""
    if service == "instagram":
        return {"title": episode["title"], "media_type": "STORIES"}
    page = {"facebook_page_id": settings["page_id"]} if settings["page_id"] else {}
    return {"title": episode["title"], "facebook_media_type": "STORIES", **page}


def upload_post(service, ep, episode, video_url, thumb_url, when, settings, story=False):
    """One network, one request: scheduled at `when` (UTC datetime) or posted now. -> {"id", "dueAt", "via", ...}."""
    tag = f"{ep}-{service}-story" if story else f"{ep}-{service}"
    fields = story_fields(service, episode, settings) if story else upload_post_fields(service, episode, settings, thumb_url)
    timing = {"async_upload": True} if when == NOW else {"scheduled_date": schedule.iso(when)}
    body = {"user": settings["user"], "platform": [service], "video": video_url, "external_id": tag,
            **fields, **timing}
    headers = upload_post_headers(settings, "application/json")
    if when != NOW:  # a retried request (timeout, crash before state is saved) replays the first job, not a new one
        headers = {**headers, "Idempotency-Key": f"{tag}-{timing['scheduled_date']}"}
    _, raw = http("POST", f"{UPLOAD_POST_API}/upload", headers, json.dumps(body, ensure_ascii=False).encode(), 120)
    reply = upload_post_json(raw)
    job = reply.get("job_id") if when != NOW else reply.get("request_id")
    if reply.get("success") is False or not job:
        raise RuntimeError(f"upload-post: {reply.get('message') or reply.get('error') or 'no job id in the reply'}")
    if when != NOW:
        return {"id": job, "dueAt": schedule.iso(when), "via": "upload-post"}
    posted = {"id": job, "dueAt": schedule.iso(now()), "via": "upload-post"}
    return posted if wait_for_upload(service, job, settings) else {**posted, "status": "processing"}


def upload_post_reason(result, reply):
    """The reason a job failed. Upload-Post puts it in error_message / error_code (or error / message on older
    replies), on the platform result or the job; the job status is the last resort."""
    for source in (result, reply):
        for key in ("error_message", "error", "message"):
            if isinstance(source.get(key), str) and source[key].strip():
                code = source.get("error_code")
                return f"{source[key].strip()} ({code})" if isinstance(code, str) and code else source[key].strip()
    return reply.get("status") or "unknown error"


def wait_for_upload(service, request_id, settings):
    """Poll a "now" upload. -> True once posted, False if still unfinished at the end; raises if it failed.
    The upload was accepted, so a status call that errors is retried, never reported as a failure: a rerun would
    post again."""
    query = urllib.parse.urlencode({"request_id": request_id})
    for seconds in ASSET_POLL_SECONDS:
        time.sleep(seconds)
        try:
            _, raw = http("GET", f"{UPLOAD_POST_API}/uploadposts/status?{query}", upload_post_headers(settings))
            reply = upload_post_json(raw)
        except RuntimeError:
            continue
        if reply.get("status") not in UPLOAD_POST_DONE:
            continue
        results = reply.get("results") if isinstance(reply.get("results"), list) else []
        result = next((r for r in results if isinstance(r, dict) and r.get("platform") == service), {})
        if reply["status"] == "failed" or result.get("success") is False:
            raise RuntimeError(f"upload-post: {upload_post_reason(result, reply)}")
        return True
    return False


# --- State ------------------------------------------------------------------------------------------------------

def state_path(ep):
    return ROOT / "episodes" / ep / "published.json"


def load_state(ep):
    path = state_path(ep)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"posts": {}}


def deletion_time(state, days=RETENTION_DAYS):
    """`days` after the last scheduled post; an upload that never got a post counts from the upload."""
    dues = [schedule.as_utc(p["dueAt"]) for p in state.get("posts", {}).values()]
    base = max(dues) if dues else schedule.as_utc(state["uploaded_at"])
    return base + timedelta(days=days)


def write_state(ep, state):
    state_path(ep).write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return state


def save_state(ep, state):
    """Write the state of an upload or post, refreshing delete_after from the scheduled times."""
    if state.get("storage_path"):
        state = {**state, "delete_after": schedule.iso(deletion_time(state))}
    return write_state(ep, state)


# --- Flow -------------------------------------------------------------------------------------------------------

def plan_times(ep, pending, when, rules, booked, moment):
    """-> ({service: "now" | datetime}, notes). Recommended slots follow the rules; explicit times only get notes."""
    others = [p for p in booked if p["episode"] != ep]
    if when is None:
        return {service: slot for _e, service, slot in schedule.recommend([ep], rules, others, moment, pending)}, []
    target = NOW if when == NOW else schedule.parse_when(when, rules, moment)
    stamp = moment if when == NOW else target
    moved = {service: schedule.window_slot(service, rules, others, moment) for service in pending} if when == NOW else {}
    moved = {service: slot for service, slot in moved.items() if slot}
    notes = [note for service in pending if service not in moved
             for note in schedule.rule_notes(service, stamp, rules, others, ep)]
    notes += [f"{service.capitalize()} waits for its upload window ({schedule.label(slot, rules)})"
              for service, slot in moved.items()]
    return {service: moved.get(service, target) for service in pending}, notes


def post_everywhere(ep, state, plan, post_to, booked):
    """Create the post on each network in `plan` with post_to(service, when), saving state after each so a crash
    never repeats one."""
    failures = {}
    for service, when in plan.items():
        try:
            post = post_to(service, when)
        except RuntimeError as err:
            failures[service] = str(err)
            continue
        state = save_state(ep, {**state, "posts": {**state["posts"], service: post}})
        booked = schedule.book(booked, ep, service, schedule.as_utc(post["dueAt"]), post["id"])
        schedule.save_booked(booked)
    return state, failures


def summary_line(service, post, rules):
    """'tiktok: Fri Dec 4, 8:00 PM', naming the publisher when it is not Buffer (old entries have no "via")."""
    via = post.get("via", "buffer")
    tag = "" if via == "buffer" else f" ({via}{', still processing' if post.get('status') == 'processing' else ''})"
    return f"{service}: {schedule.label(schedule.as_utc(post['dueAt']), rules)}{tag}"


def summary(ep, state, failures, rules, notes=(), routes=None):
    lines = [f"{ep} scheduled ({rules['name']} time):"]
    lines += [summary_line(service, post, rules) for service, post in state["posts"].items()]
    if notes:
        lines.append(f"Note: {'; '.join(notes)}.")
    lines += [f"Failed {service}: {reason}" for service, reason in failures.items()]
    if "youtube" not in (routes or {}):
        lines.append("YouTube stays manual.")
    return "\n".join(lines)


def prepare_buffer(ep, url, services):
    """Buffer lookups and the asset upload, done only when a network goes to Buffer.
    -> (post_to(service, when), {service: problem})."""
    org = organization_id()
    only = {i.strip() for i in os.environ.get("BUFFER_CHANNEL_IDS", "").split(",") if i.strip()}
    chosen, problems = pick_channels(fetch_channels(org), only, services)
    asset_id = upload_asset(org, url, f"{ep}.mp4") if chosen else None

    def post_to(service, episode, when):
        post = create_post(chosen[service], posts.platform_text(episode, service), asset_id, when)
        return {**post, "via": "buffer"}
    return post_to, problems


def upload_thumbnail(ep, video, state):
    """Put epNN-thumbnail.jpg (next to the mp4) in the bucket for the YouTube cover. -> (state, url or None)."""
    thumb = Path(video).with_name(f"{ep}-thumbnail.jpg")
    if not thumb.exists():
        return state, None
    object_path = f"{ep}/{ep}-thumbnail.jpg"
    url = upload_file(thumb, object_path, "image/jpeg")
    return save_state(ep, {**state, "thumbnail_path": object_path}), url


def post_stories(ep, episode, video, state, plan, routes, settings):
    """After the Reel is up, post epNN-story.mp4 (next to the mp4) as a Story on Instagram and Facebook. Extra reach only:
    a failure is a note, never a failed publish. STORIES=false turns it off. -> (state, notes)."""
    clip = Path(video).with_name(f"{ep}-story.mp4")
    done = state.get("stories", {})
    todo = [s for s in STORY_SERVICES if s in plan and s in state["posts"] and s not in done and routes[s] == "upload-post"]
    if not todo or not clip.exists() or os.environ.get("STORIES", "").strip().lower() == "false":
        return state, []
    notes, object_path = [], f"{ep}/{ep}-story.mp4"
    try:
        url = upload_file(clip, object_path)
    except RuntimeError as err:
        return state, [f"no Stories (upload failed: {err})"]
    state = save_state(ep, {**state, "story_path": object_path})
    for service in todo:
        when = NOW if plan[service] == NOW else plan[service] + STORY_DELAY
        try:
            post = upload_post(service, ep, episode, url, None, when, settings, story=True)
        except RuntimeError as err:
            notes.append(f"{service.capitalize()} Story failed: {err}")
            continue
        state = save_state(ep, {**state, "stories": {**state.get("stories", {}), service: post}})
        notes.append(f"{service.capitalize()} Story " + ("scheduled" if when != NOW else "still processing" if post.get("status") else "posted"))
    return state, notes


def publish(ep, video, when=None):
    """-> exit code: 0 when every network has a post, 1 when some failed. `when`: None, "now" or "YYYY-MM-DD HH:mm"."""
    chat = os.environ["TELEGRAM_CHAT_ID"].strip()
    try:
        config = load_config()
    except ConfigError as err:
        poll.reply(chat, f"{ep} not published: {err}")
        return 1
    routes = config["routes"]
    state = load_state(ep)
    pending = [service for service in routes if service not in state["posts"]]
    if not pending:
        poll.reply(chat, f"{ep} is already published.")
        return 0
    episode = json.loads((ROOT / "episodes" / ep / "episode.json").read_text(encoding="utf-8"))
    errors, _warnings = posts.validate(episode)
    if errors:
        poll.reply(chat, f"{ep} not published: " + "; ".join(errors))
        return 1
    if not Path(video).exists():
        poll.reply(chat, f"{ep} not published: no video at {video}. The build artifact may have expired; rebuild {ep}.")
        return 1
    try:
        rules = schedule.load_rules(platforms=tuple(routes))
        booked = schedule.load_booked()
        plan, notes = plan_times(ep, pending, when, rules, booked, now())
    except schedule.ScheduleError as err:
        poll.reply(chat, f"{ep} not published: {err}")
        return 1
    # "revision" in published.json marks a fixed video posted again: a new file name, so no cache serves the old one
    revision = state.get("revision")
    object_path = f"{ep}/{ep}-r{revision}.mp4" if revision else f"{ep}/{ep}.mp4"
    url = upload_file(video, object_path)
    # state is recorded before any publisher runs, so cleanup finds the file if a later step fails
    state = save_state(ep, {**state, "storage_path": object_path, "uploaded_at": now().isoformat(), "deleted_at": None})
    buffer_services = tuple(service for service in plan if routes[service] == "buffer")
    to_buffer, problems = prepare_buffer(ep, url, buffer_services) if buffer_services else (None, {})
    thumb_url = None
    if routes.get("youtube") == "upload-post" and "youtube" in plan:
        try:
            state, thumb_url = upload_thumbnail(ep, video, state)
        except RuntimeError:  # the Short still posts, with YouTube's own cover
            notes = [*notes, "YouTube cover not set (thumbnail upload failed)"]

    def post_to(service, moment):
        if routes[service] == "buffer":
            return to_buffer(service, episode, moment)
        return upload_post(service, ep, episode, url, thumb_url, moment, config["upload_post"])

    postable = {service: moment for service, moment in plan.items() if service not in problems}
    state, post_failures = post_everywhere(ep, state, postable, post_to, booked)
    failures = {**problems, **post_failures}
    state, story_notes = post_stories(ep, episode, video, state, postable, routes, config.get("upload_post"))
    notes = [*notes, *story_notes]
    poll.reply(chat, summary(ep, state, failures, rules, notes, routes))
    return 1 if failures else 0


def cleanup(days=RETENTION_DAYS):
    """Delete bucket files whose deletion time has passed. -> (episodes cleaned, {episode: error})."""
    cleaned, errors = [], {}
    for path in sorted(ROOT.glob("episodes/*/published.json")):
        ep = path.parent.name
        state = json.loads(path.read_text(encoding="utf-8"))
        if state.get("deleted_at") or not state.get("storage_path"):
            continue
        due = schedule.as_utc(state["delete_after"]) if state.get("delete_after") else deletion_time(state, days)
        if now() < due:
            continue
        try:
            delete_objects([state[key] for key in ("storage_path", "thumbnail_path", "story_path") if state.get(key)])
        except RuntimeError as err:
            errors[ep] = str(err)
            continue
        write_state(ep, {**state, "deleted_at": now().isoformat()})  # keeps delete_after as it was
        cleaned.append(ep)
    return cleaned, errors


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("episodes", nargs="*", help="episode ids, for example ep02 ep03")
    parser.add_argument("--when", default="", help='"now" or "YYYY-MM-DD HH:mm" (Manila time); default: recommended slots')
    parser.add_argument("--video", help="final mp4 for a single episode")
    parser.add_argument("--video-dir", help="folder holding epNN/epNN.mp4 per episode (default episodes/epNN/out)")
    parser.add_argument("--cleanup", action="store_true", help="delete expired bucket files instead of publishing")
    args = parser.parse_args(argv)
    build.load_env()
    if args.cleanup:
        cleaned, errors = cleanup()
        print(f"deleted from bucket: {', '.join(cleaned) or 'nothing'}")
        for ep, reason in errors.items():
            print(f"{ep}: {reason}", file=sys.stderr)
        return 1 if errors else 0
    if not args.episodes or not all(EPISODE_ID.match(ep) for ep in args.episodes):
        parser.error("expected episode ids like ep01, or --cleanup")
    if len(args.episodes) > 1 and (args.when.strip() or args.video):
        parser.error("--when and --video work with one episode; a batch uses the recommended slots")
    when = args.when.strip() or None
    codes = []
    for ep in args.episodes:
        if args.video:
            video = args.video
        elif args.video_dir:
            video = Path(args.video_dir) / ep / f"{ep}.mp4"
        else:
            video = ROOT / "episodes" / ep / "out" / f"{ep}.mp4"
        codes.append(publish(ep, video, when))
    return 1 if any(codes) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
