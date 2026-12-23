"""Posting schedule: recommended slots, explicit-time parsing and the booked-slot state.

schedule.json (repo root) holds the rules. They drive RECOMMENDED times only. A time the user types, or "now",
always wins: it is scheduled anyway and `rule_notes` says which rule it breaks.

state/schedule.json holds every post booked so far, so a batch staggers correctly across runs. Only the publish
workflow writes it.
"""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parent
RULES_FILE = ROOT / "schedule.json"
STATE_FILE = ROOT / "state" / "schedule.json"
PLATFORMS = ("facebook", "instagram", "tiktok", "youtube")
DEFAULT_PLATFORMS = PLATFORMS[:3]  # the networks the default PUBLISH_ROUTES posts
MIN_LEAD = timedelta(minutes=5)  # a slot closer than this is treated as missed: publishers need a future time
SLOT_GAP = timedelta(minutes=15)  # a window slot this close to a booked post counts as taken
SEARCH_DAYS = 366  # a rule set that never yields a slot must not loop forever
WHEN_FORMAT = re.compile(r"^(\d{4})-(\d{2})-(\d{2})[ T](\d{1,2}):(\d{2})$")
TIME_FORMAT = re.compile(r"^(\d{1,2}):(\d{2})$")


class ScheduleError(ValueError):
    """A message safe to show the user in Telegram."""


def parse_clock(text):
    match = TIME_FORMAT.match(str(text))
    if not match or int(match[1]) > 23 or int(match[2]) > 59:
        raise ScheduleError(f"bad slot time {text!r}: expected HH:mm")
    return int(match[1]), int(match[2])


def load_windows(raw):
    """Optional "now_windows": when a network may take a "now" post, and the slots a post outside it moves to."""
    windows = {}
    for platform, w in raw.items():
        if platform not in PLATFORMS or not isinstance(w, dict) or not w.get("slots"):
            raise ScheduleError(f"schedule.json: bad now_windows entry for {platform}")
        start, end = parse_clock(w.get("from")), parse_clock(w.get("to"))
        slots = sorted(parse_clock(s) for s in w["slots"])
        limit = w.get("max_per_day", len(slots))
        if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
            raise ScheduleError(f"schedule.json: now_windows {platform} max_per_day must be an integer of at least 1")
        if not all(start <= s <= end for s in slots):
            raise ScheduleError(f"schedule.json: now_windows {platform} has a slot outside its window")
        windows[platform] = {"from": start, "to": end, "slots": slots, "max_per_day": limit}
    return windows


def load_rules(path=None, platforms=DEFAULT_PLATFORMS):
    """`platforms` must each have a slot (publish passes the routed networks); other known slots are kept too."""
    path = path or RULES_FILE
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise ScheduleError(f"cannot read schedule.json: {err}") from None
    try:
        zone = ZoneInfo(raw["timezone"])
    except (KeyError, ZoneInfoNotFoundError, ValueError):
        raise ScheduleError(f"schedule.json: unknown timezone {raw.get('timezone')!r}") from None
    slots = raw.get("slots", {})
    missing = [p for p in platforms if p not in slots]
    if missing:
        raise ScheduleError(f"schedule.json: no slot for {', '.join(missing)}")
    limit = raw.get("max_per_platform_per_day", 1)
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ScheduleError("schedule.json: max_per_platform_per_day must be an integer of at least 1")
    return {
        "zone": zone,
        "name": raw["timezone"],
        "slots": {p: parse_clock(slots[p]) for p in PLATFORMS if p in slots},
        "max_per_day": limit,
        "skip_weekends": bool(raw.get("skip_weekends", False)),
        "windows": load_windows(raw.get("now_windows", {})),
    }


def parse_when(text, rules, now):
    """'2026-12-10 18:30' (local time in the schedule zone) -> aware UTC datetime. Rejects bad and past times."""
    match = WHEN_FORMAT.match(text.strip())
    if not match:
        raise ScheduleError("Time must look like YYYY-MM-DD HH:mm, for example 2026-12-10 18:30.")
    year, month, day, hour, minute = (int(g) for g in match.groups())
    try:
        local = datetime(year, month, day, hour, minute, tzinfo=rules["zone"])
    except ValueError:
        raise ScheduleError(f"{text.strip()} is not a real date and time.") from None
    moment = local.astimezone(timezone.utc)
    if moment < now + MIN_LEAD:
        raise ScheduleError(f"{label(moment, rules)} is in the past. Now is {label(now, rules)} ({rules['name']}).")
    return moment


def label(moment, rules):
    """'Fri Dec 4, 8:00 AM' in the schedule zone."""
    local = moment.astimezone(rules["zone"])
    return f"{local:%a %b} {local.day}, {local.hour % 12 or 12}:{local:%M} {'AM' if local.hour < 12 else 'PM'}"


def as_utc(iso_text):
    return datetime.fromisoformat(iso_text.replace("Z", "+00:00")).astimezone(timezone.utc)


def iso(moment):
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# --- booked slots -----------------------------------------------------------------------------------------------

def load_booked(path=None):
    path = Path(path or STATE_FILE)
    return json.loads(path.read_text(encoding="utf-8"))["posts"] if path.exists() else []


def save_booked(posts, path=None):
    path = Path(path or STATE_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = sorted(posts, key=lambda p: (p["at"], p["platform"], p["episode"]))
    path.write_text(json.dumps({"posts": ordered}, indent=2) + "\n", encoding="utf-8")


def book(posts, episode, platform, moment, post_id=None):
    entry = {"episode": episode, "platform": platform, "at": iso(moment)}
    if post_id:
        entry["post"] = post_id
    return [*[p for p in posts if (p["episode"], p["platform"]) != (episode, platform)], entry]


def count_on_day(posts, platform, day, rules):
    return sum(1 for p in posts if p["platform"] == platform and as_utc(p["at"]).astimezone(rules["zone"]).date() == day)


# --- recommendation ---------------------------------------------------------------------------------------------

def is_weekend(day):
    return day.weekday() >= 5


def next_slot(platform, rules, booked, now):
    """Next free slot for the platform: later than now, not on a skipped weekend, under the per-day cap."""
    hour, minute = rules["slots"][platform]
    today = now.astimezone(rules["zone"]).date()
    for offset in range(SEARCH_DAYS):
        day = today + timedelta(days=offset)
        if rules["skip_weekends"] and is_weekend(day):
            continue
        if count_on_day(booked, platform, day, rules) >= rules["max_per_day"]:
            continue
        moment = datetime(day.year, day.month, day.day, hour, minute, tzinfo=rules["zone"]).astimezone(timezone.utc)
        if moment >= now + MIN_LEAD:
            return moment
    raise ScheduleError(f"no free {platform} slot in the next {SEARCH_DAYS} days")


def window_slot(platform, rules, booked, now):
    """Where a "now" post goes on a network with a now_window: None = inside the window (or no window), post now;
    else the next slot of the window that no booked post is within SLOT_GAP of, on a day under the window's cap."""
    window = rules.get("windows", {}).get(platform)
    local = now.astimezone(rules["zone"])
    if not window or window["from"] <= (local.hour, local.minute) <= window["to"]:
        return None
    taken = [as_utc(p["at"]) for p in booked if p["platform"] == platform]
    for offset in range(SEARCH_DAYS):
        day = local.date() + timedelta(days=offset)
        if count_on_day(booked, platform, day, rules) >= window["max_per_day"]:
            continue
        for hour, minute in window["slots"]:
            slot = datetime(day.year, day.month, day.day, hour, minute, tzinfo=rules["zone"]).astimezone(timezone.utc)
            if slot >= now + MIN_LEAD and all(abs(slot - t) >= SLOT_GAP for t in taken):
                return slot
    raise ScheduleError(f"no free {platform} slot in the next {SEARCH_DAYS} days")


def recommend(episodes, rules, booked, now, platforms=DEFAULT_PLATFORMS):
    """-> [(episode, platform, datetime)] in order. Each booking is counted before the next episode is placed,
    so a batch lands on successive free days instead of piling onto one."""
    plan, current = [], list(booked)
    for episode in episodes:
        for platform in platforms:
            moment = next_slot(platform, rules, current, now)
            current = book(current, episode, platform, moment)
            plan.append((episode, platform, moment))
    return plan


def rule_notes(platform, moment, rules, booked, episode=None):
    """One line per rule an explicit time breaks. `booked` may hold this episode's own booking: it is ignored."""
    notes, local = [], moment.astimezone(rules["zone"])
    others = [p for p in booked if p["episode"] != episode]
    already = count_on_day(others, platform, local.date(), rules)
    if already >= rules["max_per_day"]:
        notes.append(f"{ordinal(already + 1)} {platform.capitalize()} post on {local:%a %b} {local.day}")
    if rules["skip_weekends"] and is_weekend(local.date()):
        notes.append(f"{platform.capitalize()} post on a weekend ({local:%A})")
    return notes


def ordinal(number):
    suffix = "th" if 10 <= number % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th")
    return f"{number}{suffix}"
