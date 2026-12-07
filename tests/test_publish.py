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
os.environ.pop("BUFFER_ORGANIZATION_ID", None)
os.environ.pop("BUFFER_CHANNEL_IDS", None)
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
    """A temp repo plus scripted Supabase and Buffer. Every request is recorded in self.requests."""

    def __init__(self, channels=CHANNELS, asset_replies=None, rejects=(), bucket_exists=True, episode=None):
        self.requests, self.sent, self.channels, self.rejects = [], [], channels, set(rejects)
        self.bucket_exists, self.moment = bucket_exists, NOW
        self.asset_replies = list(asset_replies or [(200, {"id": "asset-1", "status": "ready"})])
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
        self.tmp.cleanup()

    def http(self, method, url, headers, body=None, timeout=60):
        self.requests.append((method, url, body))
        if url.endswith("/storage/v1/bucket"):
            self.bucket_exists = True
            return 200, b"{}"
        if "/storage/v1/object/" in url:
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


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
