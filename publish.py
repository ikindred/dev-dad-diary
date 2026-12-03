#!/usr/bin/env python3
"""Publish approved episodes, and clean up afterwards. Run by .github/workflows/publish.yml and cleanup.yml.

Usage: python3 publish.py ep02 [ep03 ...] [--when now|"YYYY-MM-DD HH:mm"] [--video-dir DIR]
           upload, schedule on Facebook, Instagram and TikTok, report to Telegram
       python3 publish.py --cleanup
           delete bucket files whose last post went out RETENTION_DAYS ago

Needs SUPABASE_URL, SUPABASE_SERVICE_KEY, BUFFER_API_KEY (scopes: posts:write, account:read, assets:write,
assets:read), TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID. Optional: BUFFER_ORGANIZATION_ID (when the key sees several
organizations), BUFFER_CHANNEL_IDS (comma separated, when an organization has several channels per network).

When to post:
  no --when   the recommended slot per network from schedule.json: next free slot, weekends skipped, one post per
              network per day, counting what state/schedule.json already holds. Several episodes are placed in turn.
  --when now  share immediately (Buffer shareNow).
  --when T    that time, Manila time (the schedule.json timezone), on all three networks.
Explicit times and "now" ignore the rules: they are scheduled anyway and the confirmation says which rule they break.

Flow: the mp4 goes to the public Supabase bucket, Buffer downloads it from that URL as an asset, then one post per
network is created with its own text (posts.py). Buffer keeps the asset for as long as a post uses it, so the bucket
copy is kept until RETENTION_DAYS after the last scheduled post, then cleanup deletes it.

State is episodes/epNN/published.json (posts, delete_after) and state/schedule.json (booked slots), committed by the
workflow. A network that already has a post is skipped, so an approve sent twice, or a rerun after a partial failure,
never posts twice. YouTube stays manual.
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
SERVICES = schedule.PLATFORMS
NOW = "now"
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


# --- Supabase storage -------------------------------------------------------------------------------------------

def storage_headers(content_type):
    key = os.environ["SUPABASE_SERVICE_KEY"]
    return {"Authorization": f"Bearer {key}", "apikey": key, "Content-Type": content_type}


def create_bucket():
    base = os.environ["SUPABASE_URL"].rstrip("/")
    body = json.dumps({"id": BUCKET, "name": BUCKET, "public": True}).encode()
    http("POST", f"{base}/storage/v1/bucket", storage_headers("application/json"), body)


def upload_video(video, object_path):
    """Upload (replacing any earlier copy) and return the public URL. Creates the public bucket on first use."""
    base = os.environ["SUPABASE_URL"].rstrip("/")
    headers = {**storage_headers("video/mp4"), "x-upsert": "true"}
    url, data = f"{base}/storage/v1/object/{BUCKET}/{object_path}", Path(video).read_bytes()
    try:
        http("POST", url, headers, data, timeout=300)
    except RuntimeError as err:
        if "NoSuchBucket" not in str(err):
            raise
        create_bucket()
        http("POST", url, headers, data, timeout=300)
    return f"{base}/storage/v1/object/public/{BUCKET}/{object_path}"


def delete_video(object_path):
    base = os.environ["SUPABASE_URL"].rstrip("/")
    body = json.dumps({"prefixes": [object_path]}).encode()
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


def pick_channels(channels, only_ids):
    """-> ({service: channel}, {service: problem}): exactly one candidate channel per network is needed."""
    chosen, problems = {}, {}
    for service in SERVICES:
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
    notes = [note for service in pending for note in schedule.rule_notes(service, stamp, rules, others, ep)]
    return {service: target for service in pending}, notes


def post_everywhere(ep, state, plan, chosen, episode, asset_id, booked):
    """Create the post on each network in `plan`, saving state after each so a crash never repeats one."""
    failures = {}
    for service, when in plan.items():
        try:
            post = create_post(chosen[service], posts.platform_text(episode, service), asset_id, when)
        except RuntimeError as err:
            failures[service] = str(err)
            continue
        state = save_state(ep, {**state, "posts": {**state["posts"], service: post}})
        booked = schedule.book(booked, ep, service, schedule.as_utc(post["dueAt"]), post["id"])
        schedule.save_booked(booked)
    return state, failures


def summary(ep, state, failures, rules, notes=()):
    lines = [f"{ep} scheduled ({rules['name']} time):"]
    lines += [f"{service}: {schedule.label(schedule.as_utc(p['dueAt']), rules)}" for service, p in state["posts"].items()]
    if notes:
        lines.append(f"Note: {'; '.join(notes)}.")
    lines += [f"Failed {service}: {reason}" for service, reason in failures.items()]
    lines.append("YouTube stays manual.")
    return "\n".join(lines)


def publish(ep, video, when=None):
    """-> exit code: 0 when every network has a post, 1 when some failed. `when`: None, "now" or "YYYY-MM-DD HH:mm"."""
    chat = os.environ["TELEGRAM_CHAT_ID"].strip()
    state = load_state(ep)
    pending = [service for service in SERVICES if service not in state["posts"]]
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
        rules = schedule.load_rules()
        booked = schedule.load_booked()
        plan, notes = plan_times(ep, pending, when, rules, booked, now())
    except schedule.ScheduleError as err:
        poll.reply(chat, f"{ep} not published: {err}")
        return 1
    object_path = f"{ep}/{ep}.mp4"
    url = upload_video(video, object_path)
    state = save_state(ep, {**state, "storage_path": object_path, "uploaded_at": now().isoformat(), "deleted_at": None})
    org = organization_id()  # state is recorded before Buffer runs, so cleanup finds the file if a later step fails
    only = {i.strip() for i in os.environ.get("BUFFER_CHANNEL_IDS", "").split(",") if i.strip()}
    chosen, problems = pick_channels(fetch_channels(org), only)
    postable = {service: moment for service, moment in plan.items() if service in chosen}
    failures = {service: problems[service] for service in plan if service in problems}
    if postable:
        asset_id = upload_asset(org, url, f"{ep}.mp4")
        state, post_failures = post_everywhere(ep, state, postable, chosen, episode, asset_id, booked)
        failures = {**failures, **post_failures}
    poll.reply(chat, summary(ep, state, failures, rules, notes))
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
            delete_video(state["storage_path"])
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
