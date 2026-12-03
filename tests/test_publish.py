"""Self-check for publish.py. Run: python3 tests/test_publish.py"""
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import timedelta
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

CHANNELS = [
    {"id": "c-fb", "service": "facebook", "type": "page", "metadata": None},
    {"id": "c-ig", "service": "instagram", "type": "business", "metadata": {"defaultToReminders": False}},
    {"id": "c-tt", "service": "tiktok", "type": "profile", "metadata": {"defaultToReminders": False}},
]


class World:
    """A temp repo plus scripted Supabase and Buffer. Every request is recorded in self.requests."""

    def __init__(self, channels=CHANNELS, asset_replies=None, rejects=(), bucket_exists=True):
        self.requests, self.sent, self.channels, self.rejects = [], [], channels, set(rejects)
        self.bucket_exists = bucket_exists
        self.asset_replies = list(asset_replies or [(200, {"id": "asset-1", "status": "ready"})])
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "episodes" / "ep01").mkdir(parents=True)
        (self.root / "episodes" / "ep01" / "episode.json").write_text(json.dumps({"title": 'Dad "joke" 🎬'}))
        self.video = self.root / "ep01.mp4"
        self.video.write_bytes(b"mp4")
        self.real = (publish.http, publish.ROOT, publish.time.sleep, publish.poll.reply)
        publish.http, publish.ROOT = self.http, self.root
        publish.time.sleep = lambda _seconds: None
        publish.poll.reply = lambda _chat, text: self.sent.append(text)

    def close(self):
        publish.http, publish.ROOT, publish.time.sleep, publish.poll.reply = self.real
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
                post = {"id": f"post-{channel}", "dueAt": "2026-12-05T15:00:00Z"}
                data = {"createPost": {"__typename": "PostActionSuccess", "post": post}}
        return 200, json.dumps({"data": data}).encode()

    def mutations(self):
        return [json.loads(b)["query"] for m, u, b in self.requests if u == publish.BUFFER_API and b"createPost" in b]

    def state(self):
        return json.loads((self.root / "episodes" / "ep01" / "published.json").read_text())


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


def test_post_query_has_reel_metadata_and_escaped_text():
    world = World()
    try:
        for channel in CHANNELS:
            publish.create_post(channel, 'Dad "joke"\nline 🎬', "asset-1")
        facebook, instagram, tiktok = world.mutations()
    finally:
        world.close()
    assert "facebook: { type: reel }" in facebook
    assert "instagram: { type: reel, shouldShareToFeed: true }" in instagram
    assert "metadata" not in tiktok
    assert '"Dad \\"joke\\"\\nline 🎬"' in facebook
    assert "mode: addToQueue" in tiktok and 'video: { id: "asset-1" }' in tiktok


def test_publish_uploads_then_queues_every_network_and_reports():
    world = World()
    try:
        code = publish.publish("ep01", world.video)
        first = world.requests[0]
        state, sent = world.state(), world.sent
        upload_call = next(r for r in world.requests if r[1] == publish.BUFFER_UPLOADS)
    finally:
        world.close()
    public = "https://proj.supabase.co/storage/v1/object/public/ddd-videos/ep01/ep01.mp4"
    assert code == 0
    assert first[:2] == ("POST", "https://proj.supabase.co/storage/v1/object/ddd-videos/ep01/ep01.mp4")
    assert json.loads(upload_call[2])["url"] == public
    assert set(state["posts"]) == {"facebook", "instagram", "tiktok"} and state["storage_path"] == "ep01/ep01.mp4"
    assert "ep01 queued" in sent[0] and "YouTube stays manual" in sent[0]


def test_missing_bucket_is_created_public_then_the_upload_is_retried():
    world = World(bucket_exists=False)
    try:
        assert publish.publish("ep01", world.video) == 0
        calls = [(m, u.rsplit("/storage/v1/", 1)[1], b) for m, u, b in world.requests if "/storage/v1/" in u]
    finally:
        world.close()
    assert [c[1] for c in calls] == ["object/ddd-videos/ep01/ep01.mp4", "bucket", "object/ddd-videos/ep01/ep01.mp4"]
    assert json.loads(calls[1][2]) == {"id": "ddd-videos", "name": "ddd-videos", "public": True}


def test_due_times_are_shown_in_utc_plus_8():
    assert publish.local_time("2026-12-03T23:48:00.000Z") == "Dec 4, 7:48 AM"
    assert publish.local_time("2026-12-04T09:22:00.000Z") == "Dec 4, 5:22 PM"
    assert publish.local_time("2026-12-04T04:00:00Z") == "Dec 4, 12:00 PM"
    assert publish.local_time("2026-12-04T16:05:00Z") == "Dec 5, 12:05 AM"


def test_second_approve_posts_nothing():
    world = World()
    try:
        publish.publish("ep01", world.video)
        before = len(world.requests)
        code = publish.publish("ep01", world.video)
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
    finally:
        world.close()
    assert len(new) == 1 and "c-ig" in new[0] and posted == {"facebook", "instagram", "tiktok"}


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


def test_cleanup_deletes_only_expired_files_once():
    world = World()
    try:
        old = (publish.now() - timedelta(days=4)).isoformat()
        (world.root / "episodes" / "ep02").mkdir()
        fresh = {"storage_path": "ep01/ep01.mp4", "uploaded_at": publish.now().isoformat(), "posts": {}}
        stale = {"storage_path": "ep02/ep02.mp4", "uploaded_at": old, "posts": {}}
        (world.root / "episodes" / "ep01" / "published.json").write_text(json.dumps(fresh))
        (world.root / "episodes" / "ep02" / "published.json").write_text(json.dumps(stale))
        cleaned, errors = publish.cleanup()
        again, _ = publish.cleanup()
        deletes = [(m, u, json.loads(b)) for m, u, b in world.requests if m == "DELETE"]
        stamped = json.loads((world.root / "episodes" / "ep02" / "published.json").read_text())["deleted_at"]
    finally:
        world.close()
    assert cleaned == ["ep02"] and errors == {} and again == [] and stamped
    expected = ("DELETE", "https://proj.supabase.co/storage/v1/object/ddd-videos", {"prefixes": ["ep02/ep02.mp4"]})
    assert deletes == [expected]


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


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
