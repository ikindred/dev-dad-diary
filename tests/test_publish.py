"""Self-check for publish.py. Run: python3 tests/test_publish.py"""
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.update(
    SUPABASE_URL="https://proj.supabase.co", SUPABASE_SERVICE_KEY="SERVICE-KEY", BUFFER_API_KEY="BUFFER-KEY",
    TELEGRAM_BOT_TOKEN="1:T", TELEGRAM_CHAT_ID="42",
)
PUBLISH_ENV = ("BUFFER_ORGANIZATION_ID", "BUFFER_CHANNEL_IDS", "PUBLISH_ROUTES", "UPLOAD_POST_API_KEY",
               "UPLOAD_POST_USER", "FACEBOOK_PAGE_ID", "YOUTUBE_PRIVACY", "TIKTOK_AIGC", "YOUTUBE_SYNTHETIC")
for _name in PUBLISH_ENV:
    os.environ.pop(_name, None)
ALL_UPLOAD_POST = "facebook=upload-post,instagram=upload-post,tiktok=upload-post,youtube=upload-post"
MIXED = "facebook=buffer,instagram=buffer,tiktok=buffer,youtube=upload-post"
import publish  # noqa: E402
import schedule  # noqa: E402
import support  # noqa: E402

NOW =datetime(2026, 12, 3, 22, 0, tzinfo=timezone.utc)  # Fri Dec 4, 6:00 AM in Manila
CHANNELS = [
    {"id": "c-fb", "service": "facebook", "type": "page", "metadata": None},
    {"id": "c-ig", "service": "instagram", "type": "business", "metadata": {"defaultToReminders": False}},
    {"id": "c-tt", "service": "tiktok", "type": "profile", "metadata": {"defaultToReminders": False}},
]
DUE = re.compile(r'dueAt: "([^"]+)"')


class World:
    """A temp repo plus scripted Supabase, Buffer and Upload-Post. Every request is recorded in self.requests.
    `env` sets publish settings (PUBLISH_ROUTES, ...) for the life of the world; `status_replies` scripts the
    Upload-Post status polls (default: completed on the first poll)."""

    def __init__(self, channels=CHANNELS, asset_replies=None, rejects=(), bucket_exists=True, episode=None,
                 env=None, status_replies=None):
        self.requests, self.sent, self.channels, self.rejects = [], [], channels, set(rejects)
        self.bucket_exists, self.moment = bucket_exists, NOW
        self.asset_replies = list(asset_replies or [(200, {"id": "asset-1", "status": "ready"})])
        self.status_replies = list(status_replies or [])
        self.upload_post_headers, self.upload_post_raw, self.fail_thumbnail = [], None, False
        self.env = dict(env or {})
        os.environ.update(self.env)
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copy(support.rules_file(), self.root / "schedule.json")  # pinned rules, not the live schedule.json
        self.add_episode("ep01", episode)
        self.video = self.root / "ep01.mp4"
        self.video.write_bytes(b"mp4")
        self.real = (publish.http, publish.ROOT, publish.time.sleep, publish.poll.reply, publish.now,
                     schedule.RULES_FILE, schedule.STATE_FILE)
        publish.http, publish.ROOT, publish.now = self.http, self.root, lambda: self.moment
        schedule.RULES_FILE, schedule.STATE_FILE = self.root / "schedule.json", self.root / "state" / "schedule.json"
        publish.time.sleep = lambda _seconds: None
        publish.poll.reply = lambda _chat, text: self.sent.append(text)

    def add_episode(self, ep, extra=None):
        folder = self.root / "episodes" / ep
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "episode.json").write_text(json.dumps({"title": 'Dad "joke" 🎬', **(extra or {})}))

    def close(self):
        (publish.http, publish.ROOT, publish.time.sleep, publish.poll.reply, publish.now,
         schedule.RULES_FILE, schedule.STATE_FILE) = self.real
        for name in PUBLISH_ENV:
            os.environ.pop(name, None)
        self.tmp.cleanup()

    def upload_post_http(self, method, url, headers, body):
        assert headers["Authorization"] == "Apikey UP-KEY"
        self.upload_post_headers.append(headers)
        if self.upload_post_raw is not None and method == "POST":
            return 200, self.upload_post_raw
        if method == "GET":  # status poll: ?request_id=req-<service>
            service = url.rsplit("req-", 1)[1]
            reply = self.status_replies.pop(0) if self.status_replies else {"status": "completed"}
            results = reply.get("results", [{"platform": service, "success": True}])
            return 200, json.dumps({**reply, "results": results}).encode()
        sent = json.loads(body)
        service = sent["platform"][0]
        if service in self.rejects:
            raise RuntimeError('POST api.upload-post.com: HTTP 403 {"success": false, "message": "not on this plan"}')
        if "scheduled_date" in sent:
            reply = {"success": True, "job_id": f"job-{service}", "scheduled_date": sent["scheduled_date"]}
            return 202, json.dumps(reply).encode()
        return 200, json.dumps({"success": True, "request_id": f"req-{service}", "total_platforms": 1}).encode()

    def http(self, method, url, headers, body=None, timeout=60):
        self.requests.append((method, url, body))
        if url.startswith(publish.UPLOAD_POST_API):
            return self.upload_post_http(method, url, headers, body)
        if url.endswith("/storage/v1/bucket"):
            self.bucket_exists = True
            return 200, b"{}"
        if "/storage/v1/object/" in url:
            if self.fail_thumbnail and url.endswith("-thumbnail.jpg"):
                raise RuntimeError("POST proj.supabase.co: HTTP 500 boom")
            if not self.bucket_exists:
                raise RuntimeError('POST proj.supabase.co: HTTP 400 {"error":"Bucket not found","code":"NoSuchBucket"}')
            return 200, b"{}"
        if url == publish.BUFFER_UPLOADS:
            status, asset = self.asset_replies[0]
            return status, json.dumps(asset).encode()
        query = json.loads(body)["query"]
        if "account {" in query:
            data = {"account": {"organizations": [{"id": "org-1"}]}}
        elif "channels(" in query:
            data = {"channels": self.channels}
        elif "assets(" in query:
            status = self.asset_replies.pop(1)[1]["status"] if len(self.asset_replies) > 1 else "ready"
            data = {"assets": {"edges": [{"node": {"id": "asset-1", "status": status}}]}}
        else:
            channel = next(c["id"] for c in self.channels if f'"{c["id"]}"' in query)
            if channel in self.rejects:
                data = {"createPost": {"__typename": "InvalidInputError", "message": "no way"}}
            else:
                due = DUE.search(query)  # shareNow has none: Buffer answers null
                post = {"id": f"post-{channel}", "dueAt": due.group(1) if due else None}
                data = {"createPost": {"__typename": "PostActionSuccess", "post": post}}
        return 200, json.dumps({"data": data}).encode()

    def uploads(self):
        """-> {service: JSON body} of every Upload-Post upload request."""
        sent = [json.loads(b) for m, u, b in self.requests if u == f"{publish.UPLOAD_POST_API}/upload"]
        return {body["platform"][0]: body for body in sent}

    def mutations(self):
        return [json.loads(b)["query"] for m, u, b in self.requests if u == publish.BUFFER_API and b"createPost" in b]

    def mutation_for(self, channel):
        return next(q for q in self.mutations() if f'"{channel}"' in q)

    def state(self, ep="ep01"):
        return json.loads((self.root / "episodes" / ep / "published.json").read_text())

    def booked(self):
        return schedule.load_booked()

    def due(self, ep, service):
        return self.state(ep)["posts"][service]["dueAt"]


def test_pick_channels_needs_exactly_one_per_network():
    chosen, problems = publish.pick_channels(CHANNELS, set())
    assert set(chosen) == {"facebook", "instagram", "tiktok"} and problems == {}
    twin = CHANNELS + [{"id": "c-fb2", "service": "facebook", "type": "page"}]
    chosen, problems = publish.pick_channels(twin, set())
    assert "facebook" not in chosen and "BUFFER_CHANNEL_IDS" in problems["facebook"]
    chosen, _ = publish.pick_channels(twin, {"c-fb2", "c-ig", "c-tt"})
    assert chosen["facebook"]["id"] == "c-fb2"
    _, problems = publish.pick_channels([c for c in CHANNELS if c["service"] != "tiktok"], set())
    assert problems == {"tiktok": "0 tiktok channels in Buffer"}


def test_scheduling_type_follows_channel_rules():
    assert publish.scheduling_type({"service": "instagram", "type": "profile"}) == "notification"
    assert publish.scheduling_type({"service": "facebook", "type": "group"}) == "notification"
    assert publish.scheduling_type({"service": "facebook", "type": "page"}) == "automatic"
    reminders = {"service": "tiktok", "type": "profile", "metadata": {"defaultToReminders": True}}
    assert publish.scheduling_type(reminders) == "notification"


def test_post_query_has_reel_metadata_escaped_text_and_a_custom_schedule():
    world = World()
    try:
        when = datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc)
        for channel in CHANNELS:
            publish.create_post(channel, 'Dad "joke"\nline 🎬', "asset-1", when)
        facebook, instagram, tiktok = world.mutations()
    finally:
        world.close()
    assert "facebook: { type: reel }" in facebook
    assert "instagram: { type: reel, shouldShareToFeed: true }" in instagram
    assert "metadata" not in tiktok
    assert '"Dad \\"joke\\"\\nline 🎬"' in facebook
    assert 'video: { id: "asset-1" }' in tiktok
    assert 'mode: customScheduled dueAt: "2026-12-07T00:00:00Z"' in tiktok and "addToQueue" not in tiktok


def test_post_now_uses_share_now_without_a_due_time():
    world = World()
    try:
        post = publish.create_post(CHANNELS[0], "hi", "asset-1", publish.NOW)
        query = world.mutations()[0]
    finally:
        world.close()
    assert "mode: shareNow" in query and 'dueAt: "' not in query
    assert post["dueAt"] == "2026-12-03T22:00:00Z"  # Buffer sent none: the post is dated to now


def test_recommended_publish_uses_schedule_slots_books_them_and_reports_local_times():
    world = World()
    try:
        code = publish.publish("ep01", world.video)
        first = world.requests[0]
        state, sent, booked = world.state(), world.sent, world.booked()
        upload_call = next(r for r in world.requests if r[1] == publish.BUFFER_UPLOADS)
        queries = {c: world.mutation_for(c) for c in ("c-fb", "c-ig", "c-tt")}
    finally:
        world.close()
    public = "https://proj.supabase.co/storage/v1/object/public/ddd-videos/ep01/ep01.mp4"
    assert code == 0
    assert first[:2] == ("POST", "https://proj.supabase.co/storage/v1/object/ddd-videos/ep01/ep01.mp4")
    assert json.loads(upload_call[2])["url"] == public
    # Fri Dec 4 at 08:00 / 12:00 / 20:00 Manila = 00:00 / 04:00 / 12:00 UTC
    assert 'dueAt: "2026-12-04T00:00:00Z"' in queries["c-fb"]
    assert 'dueAt: "2026-12-04T04:00:00Z"' in queries["c-ig"]
    assert 'dueAt: "2026-12-04T12:00:00Z"' in queries["c-tt"]
    assert set(state["posts"]) == {"facebook", "instagram", "tiktok"} and state["storage_path"] == "ep01/ep01.mp4"
    assert {(b["episode"], b["platform"], b["at"]) for b in booked} == {
        ("ep01", "facebook", "2026-12-04T00:00:00Z"), ("ep01", "instagram", "2026-12-04T04:00:00Z"),
        ("ep01", "tiktok", "2026-12-04T12:00:00Z")}
    assert sent[0].splitlines() == [
        "ep01 scheduled (Asia/Manila time):", "facebook: Fri Dec 4, 8:00 AM", "instagram: Fri Dec 4, 12:00 PM",
        "tiktok: Fri Dec 4, 8:00 PM", "YouTube stays manual."]


def test_next_episode_is_staggered_after_the_first_and_skips_the_weekend():
    world = World()
    try:
        world.add_episode("ep02")
        assert publish.publish("ep01", world.video) == 0
        assert publish.publish("ep02", world.video) == 0
        second = {s: world.due("ep02", s) for s in ("facebook", "instagram", "tiktok")}
        reply = world.sent[1]
    finally:
        world.close()
    assert second == {"facebook": "2026-12-07T00:00:00Z", "instagram": "2026-12-07T04:00:00Z", "tiktok": "2026-12-07T12:00:00Z"}
    assert "facebook: Mon Dec 7, 8:00 AM" in reply and "Note:" not in reply


def test_publish_now_posts_immediately_and_notes_the_rule_it_breaks():
    world = World()
    try:
        publish.publish("ep01", world.video)  # takes Fri Dec 4 on every network
        world.add_episode("ep02")
        code = publish.publish("ep02", world.video, publish.NOW)
        queries = world.mutations()[3:]
        reply = world.sent[1]
        booked = [b for b in world.booked() if b["episode"] == "ep02"]
    finally:
        world.close()
    assert code == 0 and len(queries) == 3 and all("mode: shareNow" in q for q in queries)
    assert "Note: 2nd Facebook post on Fri Dec 4; 2nd Instagram post on Fri Dec 4; 2nd Tiktok post on Fri Dec 4." in reply
    assert "facebook: Fri Dec 4, 6:00 AM" in reply
    assert {b["at"] for b in booked} == {"2026-12-03T22:00:00Z"}


def test_explicit_manila_time_is_used_for_every_network_without_notes_on_a_free_weekday():
    world = World()
    try:
        code = publish.publish("ep01", world.video, "2026-12-10 18:30")
        dues = {world.due("ep01", s) for s in ("facebook", "instagram", "tiktok")}
        reply = world.sent[0]
    finally:
        world.close()
    assert code == 0 and dues == {"2026-12-10T10:30:00Z"}
    assert "facebook: Thu Dec 10, 6:30 PM" in reply and "Note:" not in reply


def test_explicit_weekend_time_is_scheduled_anyway_with_a_note():
    world = World()
    try:
        code = publish.publish("ep01", world.video, "2026-12-12 10:00")
        reply, dues = world.sent[0], {world.due("ep01", s) for s in ("facebook", "instagram", "tiktok")}
    finally:
        world.close()
    assert code == 0 and dues == {"2026-12-12T02:00:00Z"}
    assert "Note: Facebook post on a weekend (Saturday); Instagram post on a weekend (Saturday)" in reply


def test_past_or_malformed_time_posts_and_uploads_nothing():
    for when, expected in (("2026-12-03 18:00", "in the past"), ("next friday", "YYYY-MM-DD HH:mm")):
        world = World()
        try:
            code, requests, sent = publish.publish("ep01", world.video, when), list(world.requests), world.sent
            has_state = (world.root / "episodes" / "ep01" / "published.json").exists()
        finally:
            world.close()
        assert code == 1 and requests == [] and not has_state, when
        assert expected in sent[0] and sent[0].startswith("ep01 not published:")


def test_each_platform_gets_its_own_text_and_hashtags_and_a_missing_block_falls_back():
    posts = {"facebook": {"text": "FB words"}, "instagram": {"text": "IG words", "hashtags": ["#devdad", "baby"]}}
    world = World(episode={"caption": "Shared caption", "posts": posts})
    try:
        publish.publish("ep01", world.video)
        facebook, instagram, tiktok = (world.mutation_for(c) for c in ("c-fb", "c-ig", "c-tt"))
    finally:
        world.close()
    assert 'text: "FB words"' in facebook
    assert 'text: "IG words\\n\\n#devdad #baby"' in instagram
    assert 'text: "Shared caption"' in tiktok


def test_without_posts_every_network_gets_the_title_as_before():
    world = World()
    try:
        publish.publish("ep01", world.video)
        queries = world.mutations()
    finally:
        world.close()
    assert len(queries) == 3 and all('text: "Dad \\"joke\\" 🎬"' in q for q in queries)


def test_a_platform_block_with_empty_text_stops_before_any_upload():
    world = World(episode={"posts": {"tiktok": {"text": "  "}}})
    try:
        code, requests, sent = publish.publish("ep01", world.video), list(world.requests), world.sent
    finally:
        world.close()
    assert code == 1 and requests == [] and "posts.tiktok.text is empty" in sent[0]


def test_missing_video_is_reported_not_crashed_on():
    world = World()
    try:
        code = publish.publish("ep01", world.root / "nope.mp4")
        sent = world.sent
    finally:
        world.close()
    assert code == 1 and "no video" in sent[0]


def test_missing_bucket_is_created_public_then_the_upload_is_retried():
    world = World(bucket_exists=False)
    try:
        assert publish.publish("ep01", world.video) == 0
        calls = [(m, u.rsplit("/storage/v1/", 1)[1], b) for m, u, b in world.requests if "/storage/v1/" in u]
    finally:
        world.close()
    assert [c[1] for c in calls] == ["object/ddd-videos/ep01/ep01.mp4", "bucket", "object/ddd-videos/ep01/ep01.mp4"]
    assert json.loads(calls[1][2]) == {"id": "ddd-videos", "name": "ddd-videos", "public": True}


def test_second_approve_posts_nothing():
    world = World()
    try:
        publish.publish("ep01", world.video)
        before = len(world.requests)
        code = publish.publish("ep01", world.video, publish.NOW)  # even "now" must not repost
        after, sent = len(world.requests), world.sent
    finally:
        world.close()
    assert code == 0 and after == before and sent[-1] == "ep01 is already published."


def test_partial_failure_is_reported_and_a_rerun_only_posts_the_missing_network():
    world = World(rejects={"c-ig"})
    try:
        assert publish.publish("ep01", world.video) == 1
        assert set(world.state()["posts"]) == {"facebook", "tiktok"}
        assert "Failed instagram: buffer InvalidInputError: no way" in world.sent[0]
        world.rejects.clear()
        before = len(world.mutations())
        assert publish.publish("ep01", world.video) == 0
        new = world.mutations()[before:]
        posted = set(world.state()["posts"])
        booked = sorted(b["platform"] for b in world.booked())
    finally:
        world.close()
    assert len(new) == 1 and "c-ig" in new[0] and posted == {"facebook", "instagram", "tiktok"}
    assert booked == ["facebook", "instagram", "tiktok"]


def test_missing_channel_fails_that_network_but_posts_the_others():
    world = World(channels=[c for c in CHANNELS if c["service"] != "tiktok"])
    try:
        code, posts, sent = publish.publish("ep01", world.video), set(world.state()["posts"]), world.sent
    finally:
        world.close()
    assert code == 1 and posts == {"facebook", "instagram"} and "Failed tiktok" in sent[0]


def test_asset_that_is_still_processing_is_polled_until_ready():
    replies = [(202, {"id": "asset-1", "status": "processing"}), (200, {"status": "processing"}), (200, {"status": "ready"})]
    world = World(asset_replies=replies)
    try:
        assert publish.publish("ep01", world.video) == 0
    finally:
        world.close()


def test_failed_asset_stops_before_any_post():
    world = World(asset_replies=[(202, {"id": "asset-1", "status": "processing"}), (200, {"status": "failed"})])
    try:
        publish.publish("ep01", world.video)
    except RuntimeError as err:
        assert "failed" in str(err) and world.mutations() == []
    else:
        raise AssertionError("a failed asset should raise")
    finally:
        world.close()


# --- bucket cleanup: 3 days after the last scheduled post, never after approval --------------------------------

def write_state(world, ep, **state):
    folder = world.root / "episodes" / ep
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "published.json").write_text(json.dumps({"storage_path": f"{ep}/{ep}.mp4", "deleted_at": None, **state}))


def iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def test_deletion_time_is_three_days_after_the_last_scheduled_post_not_after_upload():
    state = {"uploaded_at": "2026-12-03T21:36:21+00:00", "posts": {
        "facebook": {"dueAt": "2026-12-04T00:15:00.000Z"}, "tiktok": {"dueAt": "2026-12-10T12:00:00Z"}}}
    assert publish.deletion_time(state) == datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
    assert publish.deletion_time({"uploaded_at": "2026-12-03T21:36:21+00:00", "posts": {}}) == \
        datetime(2026, 12, 6, 21, 36, 21, tzinfo=timezone.utc)


def test_publishing_records_delete_after_from_the_scheduled_time_not_approval_time():
    world = World()
    try:
        publish.publish("ep01", world.video, "2026-12-20 09:00")  # approved on Dec 4, posting on Dec 20 Manila
        state = world.state()
    finally:
        world.close()
    assert state["delete_after"] == "2026-12-23T01:00:00Z"  # Dec 20 01:00Z + 3 days


def test_cleanup_keeps_a_video_whose_post_is_still_ahead_even_if_it_was_uploaded_long_ago():
    world = World()
    try:
        write_state(world, "ep02", uploaded_at=iso(NOW - timedelta(days=10)), posts={"facebook": {"dueAt": iso(NOW + timedelta(days=2))}})
        cleaned, errors = publish.cleanup()  # legacy state without delete_after: derived from the post time
        deletes = [r for r in world.requests if r[0] == "DELETE"]
    finally:
        world.close()
    assert cleaned == [] and errors == {} and deletes == []


def test_cleanup_deletes_expired_files_once_and_stamps_them():
    world = World()
    try:
        write_state(world, "ep02", uploaded_at=iso(NOW - timedelta(days=9)), delete_after=iso(NOW - timedelta(hours=1)), posts={})
        write_state(world, "ep03", uploaded_at=iso(NOW), delete_after=iso(NOW + timedelta(days=1)), posts={})
        write_state(world, "ep04", uploaded_at=iso(NOW - timedelta(days=4)), posts={})  # no posts ever: counted from upload
        cleaned, errors = publish.cleanup()
        again, _ = publish.cleanup()
        deletes = [(m, u, json.loads(b)) for m, u, b in world.requests if m == "DELETE"]
        stamped = json.loads((world.root / "episodes" / "ep02" / "published.json").read_text())
    finally:
        world.close()
    assert cleaned == ["ep02", "ep04"] and errors == {} and again == [] and stamped["deleted_at"]
    assert stamped["delete_after"] == iso(NOW - timedelta(hours=1))
    assert [d[2] for d in deletes] == [{"prefixes": ["ep02/ep02.mp4"]}, {"prefixes": ["ep04/ep04.mp4"]}]
    assert all(d[:2] == ("DELETE", "https://proj.supabase.co/storage/v1/object/ddd-videos") for d in deletes)


def test_ep01_migration_records_its_scheduled_times_and_is_not_deleted_early():
    real = json.loads((ROOT / "episodes/ep01/published.json").read_text())
    last_post = max(schedule.as_utc(p["dueAt"]) for p in real["posts"].values())
    assert schedule.as_utc(real["delete_after"]) == last_post + timedelta(days=3)
    assert real["storage_path"] == "ep01/ep01.mp4"
    # cleanup really ran on 2026-12-07: once deleted, it must have been after delete_after, never early
    assert real["deleted_at"] is None or schedule.as_utc(real["deleted_at"]) >= schedule.as_utc(real["delete_after"])
    approval_plus_3_days = schedule.as_utc(real["uploaded_at"]) + timedelta(days=3)
    assert schedule.as_utc(real["delete_after"]) > approval_plus_3_days  # the old rule would have deleted it too early
    booked = json.loads((ROOT / "state/schedule.json").read_text())["posts"]
    assert {(b["platform"], b["at"], b["post"]) for b in booked if b["episode"] == "ep01"} == {
        (s, schedule.iso(schedule.as_utc(p["dueAt"])), p["id"]) for s, p in real["posts"].items()}
    world = World()
    try:
        (world.root / "episodes" / "ep01" / "published.json").write_text(json.dumps({**real, "deleted_at": None}))  # replay from before cleanup
        world.moment = approval_plus_3_days + timedelta(minutes=1)
        assert publish.cleanup() == ([], {})  # past the old deadline, before the real one
        world.moment = last_post + timedelta(days=3, minutes=1)
        assert publish.cleanup() == (["ep01"], {})
    finally:
        world.close()


def test_http_errors_never_contain_api_keys():
    def boom(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 401, "no", {}, None)

    real = urllib.request.urlopen
    urllib.request.urlopen = boom
    try:
        publish.http("POST", "https://api.buffer.com", {"Authorization": "Bearer BUFFER-KEY"})
    except RuntimeError as err:
        assert "BUFFER-KEY" not in str(err) and "HTTP 401" in str(err)
    else:
        raise AssertionError("http() should raise")
    finally:
        urllib.request.urlopen = real


def test_episode_id_must_look_like_epNN():
    for bad in ("../ep01", "ep1", "ep01; rm", "EP01x"):
        try:
            publish.main([bad])
        except SystemExit as err:
            assert err.code == 2
        else:
            raise AssertionError(f"{bad!r} should be rejected")


def test_a_batch_cannot_carry_a_time_or_now():
    for extra in (["--when", "now"], ["--when", "2026-12-10 18:30"]):
        try:
            publish.main(["ep02", "ep03", *extra])
        except SystemExit as err:
            assert err.code == 2
        else:
            raise AssertionError("a batch with --when should be rejected")


def test_main_publishes_a_batch_in_order_from_a_video_dir():
    world = World()
    try:
        world.add_episode("ep02")
        for ep in ("ep01", "ep02"):
            (world.root / "videos" / ep).mkdir(parents=True)
            (world.root / "videos" / ep / f"{ep}.mp4").write_bytes(b"mp4")
        code = publish.main(["ep01", "ep02", "--video-dir", str(world.root / "videos")])
        first, second = world.due("ep01", "tiktok"), world.due("ep02", "tiktok")
    finally:
        world.close()
    assert code == 0 and first == "2026-12-04T12:00:00Z" and second == "2026-12-07T12:00:00Z"


# --- routes and Upload-Post ------------------------------------------------------------------------------------

UP = {"UPLOAD_POST_API_KEY": "UP-KEY"}
SETTINGS = {"key": "UP-KEY", "user": "default", "page_id": "", "privacy": "public", "tiktok_aigc": False,
            "youtube_synthetic": False}


def config_error(env):
    os.environ.update(env)
    try:
        publish.load_config()
    except publish.ConfigError as err:
        return str(err)
    finally:
        for name in PUBLISH_ENV:
            os.environ.pop(name, None)
    return None


def test_routes_are_parsed_in_network_order_and_default_to_buffer():
    assert publish.parse_routes(" youtube=upload-post , facebook=buffer ") == {"facebook": "buffer", "youtube": "upload-post"}
    assert publish.parse_routes(publish.DEFAULT_ROUTES) == {s: "buffer" for s in ("facebook", "instagram", "tiktok")}
    assert config_error({}) is None and publish.load_config()["routes"] == publish.parse_routes(publish.DEFAULT_ROUTES)


def test_bad_routes_and_settings_are_rejected_with_one_clear_line():
    cases = {
        "facebook": "should look like network=publisher",
        "myspace=buffer": "unknown network 'myspace'",
        "facebook=hootsuite": "unknown publisher 'hootsuite'",
        "youtube=buffer": "youtube=buffer is not supported",
        "facebook=buffer,facebook=upload-post": "facebook is routed twice",
        " , ": "routes no network",
    }
    for routes, expected in cases.items():
        assert expected in (config_error({"PUBLISH_ROUTES": routes, **UP}) or ""), routes
    assert "UPLOAD_POST_API_KEY is not set" in config_error({"PUBLISH_ROUTES": "youtube=upload-post"})
    assert "YOUTUBE_PRIVACY" in config_error({"PUBLISH_ROUTES": "youtube=upload-post", "YOUTUBE_PRIVACY": "secret", **UP})
    assert "TIKTOK_AIGC" in config_error({"PUBLISH_ROUTES": "tiktok=upload-post", "TIKTOK_AIGC": "maybe", **UP})
    assert config_error({"PUBLISH_ROUTES": "tiktok=upload-post", **UP}) is None  # no Buffer key needed


def test_a_bad_route_posts_and_uploads_nothing():
    world = World(env={"PUBLISH_ROUTES": "youtube=buffer"})
    try:
        code, requests, sent = publish.publish("ep01", world.video), list(world.requests), world.sent
    finally:
        world.close()
    assert code == 1 and requests == [] and sent == [
        "ep01 not published: PUBLISH_ROUTES: youtube=buffer is not supported; route youtube to upload-post"]


def test_a_routed_network_without_a_slot_stops_before_any_upload():
    world = World(env={"PUBLISH_ROUTES": "youtube=upload-post", **UP})
    try:
        rules = json.loads((world.root / "schedule.json").read_text())
        del rules["slots"]["youtube"]
        (world.root / "schedule.json").write_text(json.dumps(rules))
        code, requests, sent = publish.publish("ep01", world.video), list(world.requests), world.sent
    finally:
        world.close()
    assert code == 1 and requests == [] and "no slot for youtube" in sent[0]


def test_upload_post_fields_per_network():
    episode = {"title": "T", "caption": "Cap", "posts": {"youtube": {"title": "YT title", "description": "YT desc"}}}
    settings = {**SETTINGS, "page_id": "123", "privacy": "private", "tiktok_aigc": True, "youtube_synthetic": True}
    tiktok = publish.upload_post_fields("tiktok", episode, settings, None)
    assert tiktok == {"title": "Cap", "privacy_level": "PUBLIC_TO_EVERYONE", "post_mode": "DIRECT_POST", "is_aigc": True}
    assert publish.upload_post_fields("instagram", episode, settings, None) == {
        "title": "Cap", "media_type": "REELS", "share_to_feed": True}
    assert publish.upload_post_fields("facebook", episode, settings, None) == {
        "facebook_description": "Cap", "facebook_media_type": "REELS", "facebook_page_id": "123"}
    assert "facebook_page_id" not in publish.upload_post_fields("facebook", episode, SETTINGS, None)
    youtube = publish.upload_post_fields("youtube", episode, settings, "https://x/ep01-thumbnail.jpg")
    assert youtube == {"title": "YT title", "youtube_title": "YT title", "youtube_description": "YT desc",
                       "privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True,
                       "thumbnail_url": "https://x/ep01-thumbnail.jpg"}
    plain = publish.upload_post_fields("youtube", {"title": "T"}, SETTINGS, None)
    assert plain["privacyStatus"] == "public" and "thumbnail_url" not in plain and "youtube_description" not in plain


REAL_LONG_TITLES = {  # ep106-ep123 titles that YouTube refused (over 100 characters), and where they now end
    "AI Dad Hack #6: One month na si baby, so I said her best moments out loud and Claude wrote her a letter":
        "AI Dad Hack #6: One month na si baby",
    "AI Dad Hack #7: Standup in five minutes, baby on one arm, so I said my update out loud and Claude made it three lines":
        "AI Dad Hack #7: Standup in five minutes, baby on one arm",
    "AI Dad Hack #8: Stuck on page 12 for a month, so I sent Claude a photo of the page and it quizzed me while she slept":
        "AI Dad Hack #8: Stuck on page 12 for a month",
    "AI Dad Hack #9: Our grocery list was everywhere, so I said it out loud and Claude sorted it by store section":
        "AI Dad Hack #9: Our grocery list was everywhere",
    "AI Dad Hack #12: Bigger diaper pack, cheaper? I asked Claude for the price per piece before the 12.12 sale":
        "AI Dad Hack #12: Bigger diaper pack, cheaper?",
    "AI Dad Hack #22: Five receipts, one real Excel file. Claude builds the baby-expense tracker with formulas":
        "AI Dad Hack #22: Five receipts, one real Excel file.",
    "AI Dad Hack #23: Nine bills, one Home Screen widget. Claude builds a bills board you see every unlock":
        "AI Dad Hack #23: Nine bills, one Home Screen widget.",
}


def test_long_youtube_titles_end_at_the_last_natural_break():
    for full, short in REAL_LONG_TITLES.items():
        assert len(full) > 100 and publish.youtube_title(full) == short
    assert publish.youtube_title("x" * 100) == "x" * 100
    lesson = "Dad Lesson #3: Fever at night: what the pedia told us, and the one number to watch before you call " + "x" * 9
    assert publish.youtube_title(lesson) == "Dad Lesson #3: Fever at night"  # ": " after the prefix, the prefix kept
    commas = "AI Dad Hack #4: " + "one, " * 20  # only ", " breaks: the last one that fits
    cut = publish.youtube_title(commas)
    assert len(cut) <= 100 and cut.endswith("one") and commas.startswith(cut + ", ")
    words = "AI Dad Hack #5: " + "word " * 30  # no break at all: ends on a whole word
    cut = publish.youtube_title(words)
    assert len(cut) <= 100 and cut.endswith("word") and words.startswith(cut + " ")


def test_cut_youtube_title_puts_the_full_title_atop_the_description():
    full, short = next(iter(REAL_LONG_TITLES.items()))
    fields = publish.upload_post_fields("youtube", {"title": full, "caption": "Cap"}, SETTINGS, None)
    assert fields["title"] == fields["youtube_title"] == short
    assert fields["youtube_description"] == f"{full}\n\nCap"
    alone = publish.upload_post_fields("youtube", {"title": full}, SETTINGS, None)
    assert alone["youtube_description"] == full
    kept = publish.upload_post_fields("youtube", {"title": "Short title", "caption": "Cap"}, SETTINGS, None)
    assert kept["title"] == "Short title" and kept["youtube_description"] == "Cap"


def test_scheduled_upload_post_stores_job_ids_per_network_and_names_the_publisher():
    world = World(env={"PUBLISH_ROUTES": ALL_UPLOAD_POST, **UP})
    try:
        code = publish.publish("ep01", world.video)
        sent, state, uploads, booked = world.sent, world.state(), world.uploads(), world.booked()
        buffer_calls = [r for r in world.requests if r[1].startswith(publish.BUFFER_API) or r[1] == publish.BUFFER_UPLOADS]
    finally:
        world.close()
    public = "https://proj.supabase.co/storage/v1/object/public/ddd-videos/ep01/ep01.mp4"
    assert code == 0 and buffer_calls == []
    assert set(uploads) == {"facebook", "instagram", "tiktok", "youtube"}
    for service, body in uploads.items():
        assert body["user"] == "default" and body["platform"] == [service] and body["video"] == public
        assert body["external_id"] == f"ep01-{service}" and "async_upload" not in body
    assert uploads["youtube"]["scheduled_date"] == "2026-12-04T10:00:00Z"  # 18:00 Manila
    assert state["posts"]["youtube"] == {"id": "job-youtube", "dueAt": "2026-12-04T10:00:00Z", "via": "upload-post"}
    assert {b["platform"]: b["post"] for b in booked}["tiktok"] == "job-tiktok"
    assert "youtube: Fri Dec 4, 6:00 PM (upload-post)" in sent[0] and "YouTube stays manual" not in sent[0]


def story_world(rejects=()):
    world = World(env={"PUBLISH_ROUTES": "facebook=upload-post,instagram=upload-post,tiktok=upload-post", **UP}, rejects=rejects)
    (world.root / "ep01-story.mp4").write_bytes(b"story")
    return world


def story_posts(world):
    bodies = [json.loads(b) for m, u, b in world.requests if m == "POST" and u == f"{publish.UPLOAD_POST_API}/upload"]
    return [b for b in bodies if b["external_id"].endswith("-story")], [b for b in bodies if not b["external_id"].endswith("-story")]


def test_stories_follow_the_reels_on_instagram_and_facebook_only_and_never_twice():
    world = story_world()
    try:
        assert publish.publish("ep01", world.video, publish.NOW) == 0
        stories, reels = story_posts(world)
        state, sent = world.state(), world.sent[0]
        publish.publish("ep01", world.video, publish.NOW)
        again, _ = story_posts(world)
    finally:
        world.close()
    assert len(reels) == 3 and [s["platform"] for s in stories] == [["instagram"], ["facebook"]]
    assert stories[0]["media_type"] == "STORIES" and stories[1]["facebook_media_type"] == "STORIES"
    assert all(s["video"].endswith("/ep01/ep01-story.mp4") for s in stories) and len(again) == 2
    assert set(state["stories"]) == {"instagram", "facebook"} and set(state["posts"]) == {"facebook", "instagram", "tiktok"}
    assert "Instagram Story posted" in sent and "Facebook Story posted" in sent


def test_a_failed_story_is_a_note_not_a_failed_publish():
    world = story_world()
    real = publish.upload_post
    def flaky(*args, story=False, **kw):
        if story:
            raise RuntimeError("upload-post: too long")
        return real(*args, **kw)
    publish.upload_post = flaky
    try:
        code, state, sent = publish.publish("ep01", world.video, publish.NOW), world.state(), world.sent[0]
    finally:
        publish.upload_post = real
        world.close()
    assert code == 0 and "stories" not in state and "Instagram Story failed" in sent


def test_scheduled_stories_come_ten_minutes_later_and_can_be_turned_off():
    world = story_world()
    try:
        publish.publish("ep01", world.video, "2026-12-10 18:30")
        stories, reels = story_posts(world)
    finally:
        world.close()
    assert reels[0]["scheduled_date"] == "2026-12-10T10:30:00Z" and stories[0]["scheduled_date"] == "2026-12-10T10:40:00Z"
    world = story_world()
    os.environ["STORIES"] = "false"
    try:
        publish.publish("ep01", world.video, publish.NOW)
        off, _ = story_posts(world)
    finally:
        del os.environ["STORIES"]
        world.close()
    assert off == []


def test_now_on_upload_post_is_async_and_polled_until_done():
    world = World(env={"PUBLISH_ROUTES": "youtube=upload-post", **UP},
                  status_replies=[{"status": "processing"}, {"status": "completed"}])
    try:
        code = publish.publish("ep01", world.video, publish.NOW)
        body, post = world.uploads()["youtube"], world.state()["posts"]["youtube"]
        polls = [u for m, u, _b in world.requests if m == "GET"]
    finally:
        world.close()
    assert code == 0 and body["async_upload"] is True and "scheduled_date" not in body
    assert post == {"id": "req-youtube", "dueAt": "2026-12-03T22:00:00Z", "via": "upload-post"}
    assert polls == [f"{publish.UPLOAD_POST_API}/uploadposts/status?request_id=req-youtube"] * 2


def windowed_world():
    world = World(env={"PUBLISH_ROUTES": ALL_UPLOAD_POST, **UP})
    rules = json.loads((world.root / "schedule.json").read_text())
    rules["now_windows"] = {"youtube": {"from": "16:10", "to": "22:30", "slots": ["16:20", "18:00"], "max_per_day": 2}}
    (world.root / "schedule.json").write_text(json.dumps(rules))
    return world


def test_now_outside_the_youtube_window_posts_the_rest_and_books_the_next_free_slot():
    world = windowed_world()
    try:
        first = publish.publish("ep01", world.video, publish.NOW)  # Fri Dec 4, 6:00 AM Manila
        for ep in ("ep02", "ep03"):
            world.add_episode(ep)
        bodies = world.uploads()
        publish.publish("ep02", world.video, publish.NOW)
        publish.publish("ep03", world.video, publish.NOW)
        dues = [world.due(ep, "youtube") for ep in ("ep01", "ep02", "ep03")]
    finally:
        world.close()
    assert first == 0
    assert all(bodies[s].get("async_upload") is True for s in ("facebook", "instagram", "tiktok"))
    assert bodies["youtube"]["scheduled_date"] == "2026-12-04T08:20:00Z" and "async_upload" not in bodies["youtube"]
    assert dues == ["2026-12-04T08:20:00Z", "2026-12-04T10:00:00Z", "2026-12-05T08:20:00Z"]  # the day cap holds
    assert "Youtube waits for its upload window (Fri Dec 4, 4:20 PM)" in world.sent[0]


def test_now_inside_the_youtube_window_posts_everywhere_at_once():
    world = windowed_world()
    try:
        world.moment = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)  # 8:00 PM Manila
        publish.publish("ep01", world.video, publish.NOW)
        body = world.uploads()["youtube"]
    finally:
        world.close()
    assert body["async_upload"] is True and "scheduled_date" not in body


def test_an_explicit_time_ignores_the_window():
    world = windowed_world()
    try:
        publish.publish("ep01", world.video, "2026-12-04 09:00")
        due = world.due("ep01", "youtube")
    finally:
        world.close()
    assert due == "2026-12-04T01:00:00Z"


def test_a_failed_upload_post_job_is_that_networks_failure_and_a_rerun_retries_it():
    failed = {"status": "failed", "results": [{"platform": "youtube", "success": False, "message": "quota"}]}
    world = World(env={"PUBLISH_ROUTES": "youtube=upload-post", **UP}, status_replies=[failed])
    try:
        assert publish.publish("ep01", world.video, publish.NOW) == 1
        assert "youtube" not in world.state()["posts"] and "Failed youtube: upload-post: quota" in world.sent[0]
        assert publish.publish("ep01", world.video, publish.NOW) == 0
        posted = world.state()["posts"]
    finally:
        world.close()
    assert posted["youtube"]["id"] == "req-youtube"


def test_a_completed_job_with_a_failed_platform_reports_the_platforms_error_message():
    # ep218: status "completed", YouTube refused for the channel's daily upload limit
    reply = {"status": "completed", "results": [{"platform": "youtube", "success": False,
             "error_message": "This YouTube channel has reached the number of videos it may upload.",
             "error_code": "youtube_channel_daily_limit"}]}
    world = World(env={"PUBLISH_ROUTES": "youtube=upload-post", **UP}, status_replies=[reply])
    try:
        assert publish.publish("ep01", world.video, publish.NOW) == 1
        sent, posts = world.sent[0], world.state()["posts"]
    finally:
        world.close()
    assert "youtube" not in posts and "upload-post: completed" not in sent
    assert "reached the number of videos it may upload. (youtube_channel_daily_limit)" in sent


def test_an_upload_still_processing_at_the_end_is_recorded_so_a_rerun_never_posts_twice():
    still = [{"status": "processing"}] * len(publish.ASSET_POLL_SECONDS)
    world = World(env={"PUBLISH_ROUTES": "youtube=upload-post", **UP}, status_replies=still)
    try:
        assert publish.publish("ep01", world.video, publish.NOW) == 0
        post, reply = world.state()["posts"]["youtube"], world.sent[0]
        assert publish.publish("ep01", world.video, publish.NOW) == 0 and world.sent[-1] == "ep01 is already published."
    finally:
        world.close()
    assert post["status"] == "processing" and "(upload-post, still processing)" in reply


def test_a_plan_refusal_fails_only_that_network():
    world = World(env={"PUBLISH_ROUTES": ALL_UPLOAD_POST, **UP}, rejects={"tiktok"})
    try:
        code, posted, sent = publish.publish("ep01", world.video), set(world.state()["posts"]), world.sent[0]
    finally:
        world.close()
    assert code == 1 and posted == {"facebook", "instagram", "youtube"}
    assert "Failed tiktok: POST api.upload-post.com: HTTP 403" in sent and "not on this plan" in sent


def test_mixed_routes_make_three_buffer_posts_and_one_upload_post_job_with_the_thumbnail():
    world = World(env={"PUBLISH_ROUTES": MIXED, **UP})
    try:
        (world.root / "ep01-thumbnail.jpg").write_bytes(b"jpg")
        code = publish.publish("ep01", world.video)
        mutations, uploads, state, sent = world.mutations(), world.uploads(), world.state(), world.sent[0]
        stored = [u.rsplit("/ddd-videos/", 1)[1] for m, u, _b in world.requests if "/storage/v1/object/" in u]
        world.moment = schedule.as_utc(state["delete_after"]) + timedelta(minutes=1)
        cleaned, _ = publish.cleanup()
        deleted = [json.loads(b) for m, _u, b in world.requests if m == "DELETE"]
    finally:
        world.close()
    assert code == 0 and len(mutations) == 3 and list(uploads) == ["youtube"]
    assert stored == ["ep01/ep01.mp4", "ep01/ep01-thumbnail.jpg"]
    thumb = "https://proj.supabase.co/storage/v1/object/public/ddd-videos/ep01/ep01-thumbnail.jpg"
    assert uploads["youtube"]["thumbnail_url"] == thumb and state["thumbnail_path"] == "ep01/ep01-thumbnail.jpg"
    assert {s: p["via"] for s, p in state["posts"].items()} == {
        "facebook": "buffer", "instagram": "buffer", "tiktok": "buffer", "youtube": "upload-post"}
    assert "facebook: Fri Dec 4, 8:00 AM\n" in sent and "youtube: Fri Dec 4, 6:00 PM (upload-post)" in sent
    assert cleaned == ["ep01"] and deleted == [{"prefixes": ["ep01/ep01.mp4", "ep01/ep01-thumbnail.jpg"]}]


def test_switching_routes_never_reposts_a_network_already_published():
    world = World()
    try:
        assert publish.publish("ep01", world.video) == 0  # default routes: facebook, instagram, tiktok on Buffer
        os.environ.update(PUBLISH_ROUTES=ALL_UPLOAD_POST, **UP)
        assert publish.publish("ep01", world.video) == 0
        uploads, posts = world.uploads(), world.state()["posts"]
    finally:
        world.close()
    assert list(uploads) == ["youtube"] and set(posts) == {"facebook", "instagram", "tiktok", "youtube"}
    assert posts["facebook"]["via"] == "buffer"


def test_scheduled_requests_carry_an_idempotency_key_and_now_requests_do_not():
    world = World(env={"PUBLISH_ROUTES": "youtube=upload-post", **UP})
    try:
        publish.publish("ep01", world.video)
        scheduled = world.upload_post_headers[0]
        world.add_episode("ep02")
        publish.publish("ep02", world.video, publish.NOW)
        now_post = world.upload_post_headers[1]
    finally:
        world.close()
    assert scheduled["Idempotency-Key"] == "ep01-youtube-2026-12-04T10:00:00Z" and "Idempotency-Key" not in now_post


def test_an_unexpected_upload_post_reply_is_that_networks_failure_not_a_crash():
    for raw in (b"[]", b"null", b"<html>"):
        world = World(env={"PUBLISH_ROUTES": "youtube=upload-post", **UP})
        try:
            world.upload_post_raw = raw
            code, sent = publish.publish("ep01", world.video), world.sent[0]
        finally:
            world.close()
        assert code == 1 and "Failed youtube: upload-post: unreadable reply" in sent, raw


def test_a_failed_thumbnail_upload_still_posts_the_short_with_a_note():
    world = World(env={"PUBLISH_ROUTES": "youtube=upload-post", **UP})
    try:
        (world.root / "ep01-thumbnail.jpg").write_bytes(b"jpg")
        world.fail_thumbnail = True
        code, body, sent = publish.publish("ep01", world.video), world.uploads()["youtube"], world.sent[0]
    finally:
        world.close()
    assert code == 0 and "thumbnail_url" not in body and "YouTube cover not set" in sent


def test_legacy_posts_without_via_are_listed_as_buffer():
    rules = schedule.load_rules(support.rules_file())
    line = publish.summary_line("facebook", {"id": "p", "dueAt": "2026-12-04T00:00:00Z"}, rules)
    assert line == "facebook: Fri Dec 4, 8:00 AM"


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
