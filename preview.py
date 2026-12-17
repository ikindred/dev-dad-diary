#!/usr/bin/env python3
"""Send the review message for a built episode to Telegram. Run by .github/workflows/build.yml after the video.

Usage: python3 preview.py ep02

The message holds what approving would do: the exact text per platform, the recommended time per platform
(schedule.json and state/schedule.json as they are now), the YouTube title and description (posted by Upload-Post
when PUBLISH_ROUTES routes youtube there, otherwise for the manual upload),
any warnings from posts.py, and the reply commands. It is sent as text so it can be longer than a video caption.
Needs TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import build
import poll
import posts
import publish
import schedule

ROOT = Path(__file__).resolve().parent


def recommended_labels(ep, rules, booked, moment, platforms=schedule.DEFAULT_PLATFORMS):
    """-> {platform: 'Mon Dec 7, 8:00 AM'}: where each platform would land if the episode were approved now."""
    others = [p for p in booked if p["episode"] != ep]
    plan = schedule.recommend([ep], rules, others, moment, platforms)
    return {platform: schedule.label(slot, rules) for _e, platform, slot in plan}


def review_text(ep, episode, moment, rules_path=None, booked_path=None):
    lines = [f"{ep} review: {episode['title']}", ""]
    routes, route_problem = publish.message_routes()
    try:
        rules = schedule.load_rules(rules_path, tuple(routes))
        times = recommended_labels(ep, rules, schedule.load_booked(booked_path), moment, tuple(routes))
        zone = f" ({rules['name']})"
    except schedule.ScheduleError as err:
        times, zone = {}, ""
        lines += [f"Could not work out recommended times: {err}", ""]
    for platform in posts.PLATFORMS:
        source = "" if posts.block(episode, platform) else " [default text]"
        when = f" {times[platform]}{zone}" if platform in times else ""
        lines += [f"{platform.capitalize()}{when}{source}:", posts.platform_text(episode, platform), ""]
    title, description = posts.youtube(episode)
    youtube_when = f" {times['youtube']}{zone}" if "youtube" in times else ""
    heading = f"YouTube{youtube_when} (upload-post)" if routes.get("youtube") == "upload-post" else "YouTube (manual)"
    lines += [f"{heading}:", f"Title: {title}", f"Description: {description or '(none)'}", ""]
    _errors, warnings = posts.validate(episode)
    resolved_file = ROOT / "episodes" / ep / "build" / "episode.resolved.json"
    resolved = json.loads(resolved_file.read_text(encoding="utf-8")) if resolved_file.exists() else None
    warnings = warnings + build.episode_warnings(episode, resolved) + ([route_problem] if route_problem else [])
    lines += [f"Warning: {warning}" for warning in warnings] + ([""] if warnings else [])
    if not episode.get("autoPublish"):  # auto-posted episodes get their own hold/pause message after the build
        lines += ["Reply:", poll.command_help(ep)]
    return "\n".join(lines)


def main(argv):
    if len(argv) != 1 or not re.fullmatch(r"ep\d{2,}", argv[0]):
        sys.exit("usage: python3 preview.py epNN")
    ep = argv[0]
    build.load_env()
    episode = json.loads((ROOT / "episodes" / ep / "episode.json").read_text(encoding="utf-8"))
    poll.reply(os.environ["TELEGRAM_CHAT_ID"].strip(), review_text(ep, episode, datetime.now(timezone.utc)))


if __name__ == "__main__":
    main(sys.argv[1:])
