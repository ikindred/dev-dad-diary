#!/usr/bin/env python3
"""Auto-posting for scheduled AI Dad Hacks episodes: a 30-minute hold window, then publish now.

  python3 autopost.py queue epNN     (build.yml, after the preview went out) queue it, due 30 minutes from now,
                                     commit state/autopost.json and tell Telegram how to stop it
poll.py handles the rest every 10 minutes: "hold epNN" stops one episode, "pause" stops every auto-post until
"resume", and due() hands over the episodes whose window has passed, which poll.py publishes with "now".

Only episodes whose episode.json has "autoPublish": true are queued; everything else still waits for "approve".
build.py has already refused an AI Dad Hacks episode without a finished review ("verified"), so a queued episode
has been checked against the docs and reviewed.
"""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "state" / "autopost.json"
HOLD_MINUTES = 30
BOT = ["-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com"]


def stamp(t):
    return t.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def load():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"paused": False, "episodes": {}}


def save(state):
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def wants_auto(ep):
    path = ROOT / "episodes" / ep / "episode.json"
    return path.exists() and json.loads(path.read_text(encoding="utf-8")).get("autoPublish") is True


def queue(state, ep, now):
    """Queue (or re-queue after a rebuild) unless it was already posted or held."""
    entry = state["episodes"].get(ep, {})
    if entry.get("status") in ("posted", "held"):
        return None
    due = now + timedelta(minutes=HOLD_MINUTES)
    state["episodes"][ep] = {"status": "queued", "due": stamp(due)}
    return due


def hold(state, ep):
    entry = state["episodes"].get(ep)
    if not entry:
        raise ValueError(f"{ep} is not waiting to auto-post.")
    if entry["status"] == "posted":
        raise ValueError(f"{ep} already went out; holding is too late.")
    entry["status"] = "held"


def due(state, now):
    """Queued episodes whose window has passed, unless auto-posting is paused."""
    if state.get("paused"):
        return []
    return sorted(ep for ep, e in state["episodes"].items() if e["status"] == "queued" and parse(e["due"]) <= now)


def mark_posted(state, ep, now):
    state["episodes"][ep].update(status="posted", posted=stamp(now))


def commit(message):
    subprocess.run(["git", "add", str(STATE)], cwd=ROOT, check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode == 0:
        return
    subprocess.run(["git", *BOT, "commit", "-m", message], cwd=ROOT, check=True)
    subprocess.run(["git", *BOT, "pull", "--rebase"], cwd=ROOT, check=True)
    subprocess.run(["git", "push"], cwd=ROOT, check=True)


def queued_text(ep, local, paused, routes):
    """The Telegram notice after queueing: where and when it posts, and how to stop it."""
    import publish  # lazy: publish -> poll -> autopost
    note = " Auto-posting is paused, so it waits for 'resume'." if paused else ""
    return (f"{ep} auto-posts to {publish.network_list(routes)} around {local} (next poll after that).{note}\n"
            f"Reply 'hold {ep}' to stop it, or 'pause' to stop all auto-posts.")


def main():
    if len(sys.argv) != 3 or sys.argv[1] != "queue":
        sys.exit("usage: python3 autopost.py queue epNN")
    ep = sys.argv[2]
    if not wants_auto(ep):
        print(f"{ep} has no \"autoPublish\": true; it waits for approve")
        return
    import poll  # Telegram helpers
    import publish
    import schedule
    subprocess.run(["git", *BOT, "pull", "--rebase"], cwd=ROOT, check=True)
    state = load()
    when = queue(state, ep, datetime.now(timezone.utc))
    if when is None:
        print(f"{ep} is already {state['episodes'][ep]['status']}; not queued again")
        return
    save(state)
    commit(f"chore: queue {ep} for auto-post")
    rules = schedule.load_rules()
    routes, _problem = publish.message_routes()  # a bad value is refused, with a reply, when publish runs
    poll.reply(poll.os.environ["TELEGRAM_CHAT_ID"].strip(),
               queued_text(ep, schedule.label(when, rules), state.get("paused"), routes))


if __name__ == "__main__":
    main()
