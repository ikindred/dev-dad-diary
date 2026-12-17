"""Self-check for preview.py. Run: python3 tests/test_preview.py"""
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.update(TELEGRAM_BOT_TOKEN="1:T", TELEGRAM_CHAT_ID="42")
os.environ.pop("PUBLISH_ROUTES", None)
import poll  # noqa: E402
import preview  # noqa: E402
import support  # noqa: E402

NOW = datetime(2026, 12, 3, 22, 0, tzinfo=timezone.utc)  # Fri Dec 4, 6:00 AM in Manila
RULES = support.rules_file()


def booked_file(posts):
    tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    tmp.write(json.dumps({"posts": posts}))
    tmp.close()
    return Path(tmp.name)


def text_for(episode, booked=None):
    return preview.review_text("ep02", {"title": "Title", **episode}, NOW, RULES, booked_file(booked or []))


def test_review_lists_exact_text_per_platform_with_the_recommended_times():
    episode = {"posts": {
        "facebook": {"text": "FB caption"},
        "instagram": {"text": "IG caption", "hashtags": ["#devdad", "#baby"]},
        "tiktok": {"text": "TT caption"},
        "youtube": {"title": "YT title", "description": "YT description"}}}
    text = text_for(episode, booked=[])
    assert "Facebook Fri Dec 4, 8:00 AM (Asia/Manila):\nFB caption" in text
    assert "Instagram Fri Dec 4, 12:00 PM (Asia/Manila):\nIG caption\n\n#devdad #baby" in text
    assert "Tiktok Fri Dec 4, 8:00 PM (Asia/Manila):\nTT caption" in text
    assert "YouTube (manual):\nTitle: YT title\nDescription: YT description" in text
    assert "[default text]" not in text


def test_times_account_for_what_is_already_booked_so_ep01_pushes_ep02_to_monday():
    ep01 = [{"episode": "ep01", "platform": p, "at": at} for p, at in (
        ("facebook", "2026-12-04T00:15:00Z"), ("instagram", "2026-12-03T23:48:00Z"), ("tiktok", "2026-12-04T09:22:00Z"))]
    text = text_for({}, booked=ep01)  # ep01 holds Fri Dec 4 on every network
    assert "Facebook Mon Dec 7, 8:00 AM" in text and "Instagram Mon Dec 7, 12:00 PM" in text and "Tiktok Mon Dec 7, 8:00 PM" in text


def test_platforms_without_a_block_show_the_default_text_and_are_marked():
    text = text_for({"caption": "Shared"}, booked=[])
    assert text.count("[default text]") == 3 and text.count("\nShared\n") == 3
    assert "YouTube (manual):\nTitle: Title\nDescription: Shared" in text


def test_review_lists_every_reply_command_for_this_episode():
    text = text_for({}, booked=[])
    for line in ("approve ep02  (recommended slot per platform)", "approve ep02 now", "approve ep02 YYYY-MM-DD HH:mm",
                 "approve ep02 epMM ...", "reject ep02: note"):
        assert line in text, line


def test_auto_posted_episodes_skip_the_reply_commands():
    text = text_for({"autoPublish": True}, booked=[])
    assert "Reply:" not in text and "approve ep02" not in text
    assert "YouTube (manual):" in text


def routed_text(routes, episode):
    os.environ["PUBLISH_ROUTES"] = routes
    try:
        return text_for(episode, booked=[])
    finally:
        os.environ.pop("PUBLISH_ROUTES", None)


def test_youtube_on_upload_post_shows_its_slot_instead_of_manual():
    text = routed_text("facebook=buffer,youtube=upload-post", {"posts": {"youtube": {"title": "YT", "description": "D"}}})
    assert "YouTube Fri Dec 4, 6:00 PM (Asia/Manila) (upload-post):\nTitle: YT\nDescription: D" in text
    assert "(manual)" not in text


def test_a_bad_route_keeps_the_default_wording_and_warns():
    text = routed_text("youtube=buffer", {})
    assert "YouTube (manual):" in text and "Warning: PUBLISH_ROUTES: youtube=buffer is not supported" in text


def test_warnings_are_shown_but_do_not_stop_the_review():
    text = text_for({"posts": {"tiktok": {"text": "x" * 2300}}}, booked=[])
    assert "Warning: tiktok text is 2300 characters, over the 2200 limit" in text


def test_review_survives_a_broken_schedule_file():
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp) / "schedule.json"
        bad.write_text("{}")
        text = preview.review_text("ep02", {"title": "Title"}, NOW, bad, booked_file([]))
    assert "Could not work out recommended times" in text and "Facebook [default text]:\nTitle" in text and "approve ep02" in text


def test_a_long_review_is_sent_as_several_messages_under_the_cap():
    sent = []
    real = poll.api
    poll.api = lambda method, **params: sent.append(params["text"]) if method == "sendMessage" else []
    try:
        poll.reply("42", text_for({"posts": {"tiktok": {"text": "word " * 1500}}}, booked=[]))
    finally:
        poll.api = real
    assert len(sent) >= 2 and all(len(part) <= poll.MESSAGE_LIMIT for part in sent)


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
