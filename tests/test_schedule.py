"""Self-check for schedule.py. Run: python3 tests/test_schedule.py"""
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import schedule  # noqa: E402
import support  # noqa: E402

RULES = schedule.load_rules(support.rules_file())
MANILA = RULES["zone"]


def manila(year, month, day, hour=0, minute=0):
    return datetime(year, month, day, hour, minute, tzinfo=MANILA).astimezone(timezone.utc)


def at(moment):
    """A UTC moment as 'YYYY-MM-DD HH:mm' Manila time, for readable assertions."""
    return moment.astimezone(MANILA).strftime("%Y-%m-%d %H:%M")


def ep01_booked():
    """ep01 as migrated: one post per network on Fri Dec 4 (Manila)."""
    return [{"episode": "ep01", "platform": p, "at": when} for p, when in
            (("facebook", "2026-12-04T00:15:00Z"), ("instagram", "2026-12-03T23:48:00Z"), ("tiktok", "2026-12-04T09:22:00Z"))]


def rules_with(**changes):
    return {**RULES, **changes}


def test_fixture_rules_load():
    assert RULES["name"] == "Asia/Manila" and RULES["max_per_day"] == 1 and RULES["skip_weekends"]
    assert RULES["slots"] == {"facebook": (8, 0), "instagram": (12, 0), "tiktok": (20, 0), "youtube": (18, 0)}


def test_the_live_schedule_json_is_valid():
    live = schedule.load_rules(ROOT / "schedule.json")  # any valid values: only the shape is checked
    assert set(live["slots"]) == set(schedule.PLATFORMS) and live["max_per_day"] >= 1


def test_bad_rules_are_rejected_with_a_message():
    for change in ({"timezone": "Mars/Base"}, {"max_per_platform_per_day": 0}, {"slots": {"facebook": "8am"}}):
        with tempfile.TemporaryDirectory() as tmp:
            raw = {**support.RULES, **change}
            path = Path(tmp) / "schedule.json"
            path.write_text(json.dumps(raw))
            try:
                schedule.load_rules(path)
            except schedule.ScheduleError:
                continue
            raise AssertionError(f"{change} should be rejected")


def test_next_slot_today_when_it_is_still_ahead():
    now = manila(2026, 12, 4, 5, 50)  # Fri
    assert [at(schedule.next_slot(p, RULES, [], now)) for p in schedule.DEFAULT_PLATFORMS] == [
        "2026-12-04 08:00", "2026-12-04 12:00", "2026-12-04 20:00"]


def test_slot_inside_the_minimum_lead_counts_as_missed():
    now = manila(2026, 12, 4, 7, 57)  # 3 min before the Facebook slot
    assert at(schedule.next_slot("facebook", RULES, [], now)) == "2026-12-07 08:00"
    assert at(schedule.next_slot("instagram", RULES, [], now)) == "2026-12-04 12:00"


def test_same_day_overflow_goes_to_the_next_weekday_per_platform():
    now = manila(2026, 12, 3, 13, 0)  # Thu 1 PM: Facebook and Instagram slots are gone, TikTok is not
    assert [at(schedule.next_slot(p, RULES, [], now)) for p in schedule.DEFAULT_PLATFORMS] == [
        "2026-12-04 08:00", "2026-12-04 12:00", "2026-12-03 20:00"]


def test_friday_overflow_and_weekend_now_both_land_on_monday():
    friday_evening = manila(2026, 12, 4, 21, 0)
    saturday = manila(2026, 12, 5, 9, 0)
    for now in (friday_evening, saturday):
        assert [at(schedule.next_slot(p, RULES, [], now)) for p in schedule.DEFAULT_PLATFORMS] == [
            "2026-12-07 08:00", "2026-12-07 12:00", "2026-12-07 20:00"]


def test_weekends_are_used_when_skip_weekends_is_off():
    rules = rules_with(skip_weekends=False)
    assert at(schedule.next_slot("facebook", rules, [], manila(2026, 12, 4, 21, 0))) == "2026-12-05 08:00"


def test_ep01_booking_pushes_the_next_episode_past_the_weekend():
    now = manila(2026, 12, 4, 5, 50)
    plan = schedule.recommend(["ep02"], RULES, ep01_booked(), now)
    assert [(p, at(m)) for _e, p, m in plan] == [
        ("facebook", "2026-12-07 08:00"), ("instagram", "2026-12-07 12:00"), ("tiktok", "2026-12-07 20:00")]


def test_batch_staggers_one_per_platform_per_day_and_skips_the_weekend():
    now = manila(2026, 12, 3, 6, 0)  # Thu morning
    plan = schedule.recommend(["ep02", "ep03", "ep04"], RULES, [], now)
    facebook = [(e, at(m)) for e, p, m in plan if p == "facebook"]
    assert facebook == [("ep02", "2026-12-03 08:00"), ("ep03", "2026-12-04 08:00"), ("ep04", "2026-12-07 08:00")]
    days = [at(m)[:10] for _e, p, m in plan if p == "tiktok"]
    assert len(set(days)) == 3


def test_a_higher_daily_cap_allows_two_on_the_same_day():
    rules = rules_with(max_per_day=2)
    plan = schedule.recommend(["ep02", "ep03", "ep04"], rules, [], manila(2026, 12, 3, 6, 0))
    assert [at(m)[:10] for _e, p, m in plan if p == "facebook"] == ["2026-12-03", "2026-12-03", "2026-12-04"]


def test_day_counts_use_the_manila_calendar_not_utc():
    # 23:48 UTC on Dec 3 is 07:48 on Dec 4 in Manila: it occupies Dec 4, not Dec 3.
    booked = [{"episode": "ep01", "platform": "instagram", "at": "2026-12-03T23:48:00Z"}]
    now = manila(2026, 12, 3, 6, 0)
    assert at(schedule.next_slot("instagram", RULES, booked, now)) == "2026-12-03 12:00"
    assert schedule.count_on_day(booked, "instagram", datetime(2026, 12, 4).date(), RULES) == 1


def test_parse_when_reads_manila_time_into_utc():
    now = manila(2026, 12, 4, 6, 0)
    moment = schedule.parse_when("2026-12-10 18:30", RULES, now)
    assert moment == datetime(2026, 12, 10, 10, 30, tzinfo=timezone.utc)
    assert schedule.parse_when("2026-12-10T9:05", RULES, now) == datetime(2026, 12, 10, 1, 5, tzinfo=timezone.utc)


def test_parse_when_rejects_past_bad_and_impossible_times_with_a_clear_message():
    now = manila(2026, 12, 4, 6, 0)
    cases = {
        "2026-12-03 18:00": "in the past",
        "2026-12-04 06:02": "in the past",  # inside the 5 minute lead
        "tomorrow 9am": "YYYY-MM-DD HH:mm",
        "2026-12-10 25:00": "not a real date",
        "2026-02-30 10:00": "not a real date",
    }
    for text, expected in cases.items():
        try:
            schedule.parse_when(text, RULES, now)
        except schedule.ScheduleError as err:
            assert expected in str(err), (text, str(err))
        else:
            raise AssertionError(f"{text!r} should be rejected")


def test_explicit_times_break_rules_with_a_note_not_an_error():
    booked = ep01_booked()
    notes = schedule.rule_notes("instagram", manila(2026, 12, 4, 12, 0), RULES, booked, episode="ep02")
    assert notes == ["2nd Instagram post on Fri Dec 4"]
    saturday = manila(2026, 12, 5, 12, 0)
    assert schedule.rule_notes("tiktok", saturday, RULES, booked, episode="ep02") == ["Tiktok post on a weekend (Saturday)"]
    crowded = booked + [{"episode": "ep03", "platform": "facebook", "at": schedule.iso(manila(2026, 12, 5, 7, 0))}]
    both = schedule.rule_notes("facebook", manila(2026, 12, 5, 8, 0), RULES, crowded, episode="ep02")
    assert both == ["2nd Facebook post on Sat Dec 5", "Facebook post on a weekend (Saturday)"]


def test_explicit_time_on_a_free_weekday_has_no_notes():
    assert schedule.rule_notes("facebook", manila(2026, 12, 8, 19, 0), RULES, ep01_booked(), episode="ep02") == []


def test_own_earlier_booking_is_not_a_second_post():
    assert schedule.rule_notes("facebook", manila(2026, 12, 4, 9, 0), RULES, ep01_booked(), episode="ep01") == []


def test_booked_state_round_trips_and_rebooking_replaces():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "state" / "schedule.json"
        assert schedule.load_booked(path) == []
        posts = schedule.book([], "ep02", "tiktok", manila(2026, 12, 7, 20, 0), "p1")
        posts = schedule.book(posts, "ep02", "tiktok", manila(2026, 12, 8, 20, 0), "p2")
        schedule.save_booked(posts, path)
        assert schedule.load_booked(path) == [{"episode": "ep02", "platform": "tiktok", "at": "2026-12-08T12:00:00Z", "post": "p2"}]


def test_label_is_weekday_date_and_12_hour_clock():
    assert schedule.label(datetime(2026, 12, 3, 23, 48, tzinfo=timezone.utc), RULES) == "Fri Dec 4, 7:48 AM"
    assert schedule.label(datetime(2026, 12, 4, 16, 5, tzinfo=timezone.utc), RULES) == "Sat Dec 5, 12:05 AM"
    assert schedule.label(datetime(2026, 12, 4, 4, 0, tzinfo=timezone.utc), RULES) == "Fri Dec 4, 12:00 PM"


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
