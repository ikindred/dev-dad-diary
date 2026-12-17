"""Self-check for autopost.py and the hold/pause commands in poll.py. Run: python3 tests/test_autopost.py"""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import autopost  # noqa: E402
import poll  # noqa: E402

T0 = datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc)


def test_queue_waits_thirty_minutes_then_comes_due():
    state = {"paused": False, "episodes": {}}
    due = autopost.queue(state, "ep103", T0)
    assert due == T0 + timedelta(minutes=30)
    assert autopost.due(state, T0 + timedelta(minutes=29)) == []
    assert autopost.due(state, T0 + timedelta(minutes=30)) == ["ep103"]


def test_queued_notice_names_the_routed_networks():
    default = autopost.queued_text("ep103", "Mon Dec 7, 8:30 AM", False, {"facebook": 1, "instagram": 1, "tiktok": 1})
    assert default.startswith("ep103 auto-posts to Facebook, Instagram and TikTok around Mon Dec 7, 8:30 AM")
    routed = autopost.queued_text("ep103", "Mon Dec 7, 8:30 AM", True, {"tiktok": 1, "youtube": 1})
    assert "auto-posts to TikTok and YouTube around" in routed and "waits for 'resume'" in routed
    assert routed.endswith("Reply 'hold ep103' to stop it, or 'pause' to stop all auto-posts.")


def test_hold_and_pause_stop_it_and_posted_never_requeues():
    state = {"paused": False, "episodes": {}}
    autopost.queue(state, "ep103", T0)
    autopost.queue(state, "ep104", T0)
    autopost.hold(state, "ep103")
    later = T0 + timedelta(hours=1)
    assert autopost.due(state, later) == ["ep104"]
    state["paused"] = True
    assert autopost.due(state, later) == []
    state["paused"] = False
    autopost.mark_posted(state, "ep104", later)
    assert autopost.queue(state, "ep104", later) is None and autopost.queue(state, "ep103", later) is None
    try:
        autopost.hold(state, "ep104")
        raise AssertionError("holding a posted episode must fail")
    except ValueError:
        pass


def test_poll_understands_hold_pause_resume():
    assert poll.classify("hold ep103") == ("hold", "ep103", None)
    assert poll.classify("/pause") == ("pause", None, None)
    assert poll.classify("Resume") == ("resume", None, None)
    assert poll.classify("hold it please")[0] == "usage"
    assert poll.classify("pause the music later")[0] == "idea"


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
