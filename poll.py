#!/usr/bin/env python3
"""Poll Telegram for replies. Run by .github/workflows/poll.yml every 10 minutes.

  approve epNN                      dispatch publish.yml: recommended slot per network (schedule.json)
  approve epNN now                  publish immediately
  approve epNN YYYY-MM-DD HH:mm     that time (schedule.json timezone, Manila), all three networks
  approve epNN epMM ...             batch at recommended slots, staggered one per network per day
  reject epNN: note                 open a GitHub issue carrying the note
  hold epNN                         stop a queued auto-post (autopost.py), it then waits for approve
  pause / resume                    stop / restart every auto-post
  anything else                     append to ideas.md and push it

Only messages from TELEGRAM_CHAT_ID are read. Needs TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID and, for approve and
reject, an authenticated `gh` (GH_TOKEN in CI). This script writes no state: slot state is written by publish.yml.

State lives in Telegram: it keeps updates until a getUpdates call passes an offset past them. A run confirms
only after handling, so a crash re-reads the messages. Handling is therefore at-least-once: publish.yml must
ignore a repeated approve.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import autopost
import build
import schedule

ROOT = Path(__file__).resolve().parent
IDEAS = ROOT / "ideas.md"
MESSAGE_LIMIT = 4000  # Telegram caps a message at 4096 characters
COMMAND_WORD = re.compile(r"^/?(approve|reject|hold)\b", re.I)
HOLD = re.compile(r"^/?hold(?:@\w+)?\s+(ep\d{2,})\s*$", re.I)
TOGGLE = re.compile(r"^/?(pause|resume)(?:@\w+)?\s*$", re.I)
APPROVE = re.compile(r"^/?approve(?:@\w+)?\s+(.+)$", re.I | re.S)
REJECT = re.compile(r"^/?reject(?:@\w+)?\s+(ep\d{2,})(?:\s*:\s*(.*))?$", re.I | re.S)
EPISODE = re.compile(r"ep\d{2,}", re.I)
WHEN_TOKEN = re.compile(r"\d{4}-\d{2}-\d{2}T\d{1,2}:\d{2}")  # "2026-12-10T18:30" as one word
BOT =["-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com"]


RETRY_SAFE = {"getUpdates"}  # safe to repeat: a retried send could post the same message twice
RETRY_WAITS = (3, 6)  # seconds before the second and third tries, on network errors only


def api(method, **params):
    """Call the Telegram Bot API. Errors name the method only: the URL holds the bot token.
    Methods in RETRY_SAFE are retried on network errors (a DNS or connection blip); HTTP errors fail at once."""
    url = f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{method}"
    waits = RETRY_WAITS if method in RETRY_SAFE else ()
    for attempt in range(len(waits) + 1):
        try:
            with urllib.request.urlopen(url, urllib.parse.urlencode(params).encode(), timeout=30) as response:
                body = json.load(response)
            break
        except urllib.error.HTTPError as err:
            raise RuntimeError(f"telegram {method}: HTTP {err.code}") from None
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt == len(waits):
                raise RuntimeError(f"telegram {method}: {type(err).__name__}") from None
            time.sleep(waits[attempt])
        except ValueError as err:
            raise RuntimeError(f"telegram {method}: {type(err).__name__}") from None
    if not body.get("ok"):
        raise RuntimeError(f"telegram {method}: {body.get('description')}")
    return body["result"]


def command_help(ep="epNN", other="epMM"):
    return (
        f"approve {ep}  (recommended slot per platform)\n"
        f"approve {ep} now  (publish immediately)\n"
        f"approve {ep} YYYY-MM-DD HH:mm  (that Manila time, all 3 platforms)\n"
        f"approve {ep} {other} ...  (batch, recommended slots, staggered)\n"
        f"reject {ep}: note\n"
        f"hold {ep}  (stop its auto-post)\n"
        f"pause / resume  (all auto-posts)"
    )


USAGE = f"Commands:\n{command_help()}\nAnything else is saved to ideas.md."


def parse_approve(rest):
    """'ep02 ep03' / 'ep02 now' / 'ep02 2026-12-10 18:30' -> ((episodes), when) or None when it is not a command."""
    tokens = rest.split()
    episodes = []
    while tokens and EPISODE.fullmatch(tokens[0]):
        episodes.append(tokens.pop(0).lower())
    if not episodes:
        return None
    if not tokens:
        return tuple(dict.fromkeys(episodes)), None
    if len(tokens) == 1 and tokens[0].lower() == "now":
        return tuple(dict.fromkeys(episodes)), "now"
    if len(tokens) == 1 and WHEN_TOKEN.fullmatch(tokens[0]):
        return tuple(dict.fromkeys(episodes)), tokens[0]
    if len(tokens) == 2 and re.fullmatch(r"[\d:-]+", tokens[0]) and re.fullmatch(r"[\d:]+", tokens[1]):
        return tuple(dict.fromkeys(episodes)), f"{tokens[0]} {tokens[1]}"
    return None


def classify(text):
    """-> (kind, arg, note).
    ("approve", (("ep01",), when), "") where when is None, "now" or "YYYY-MM-DD HH:mm";
    ("reject", "ep01", note); ("usage", None, None) for a mistyped command; ("idea", text, None)."""
    text = text.strip()
    match = APPROVE.match(text)
    if match:
        parsed = parse_approve(match.group(1))
        return ("approve", parsed, "") if parsed else ("usage", None, None)
    match = REJECT.match(text)
    if match:
        return "reject", match.group(1).lower(), (match.group(2) or "").strip()
    match = HOLD.match(text)
    if match:
        return "hold", match.group(1).lower(), None
    match = TOGGLE.match(text)
    if match:
        return match.group(1).lower(), None, None
    if COMMAND_WORD.match(text):
        return "usage", None, None  # "approve ep01 thanks" is a typo, not an idea
    return "idea", text, None


def run(label, cmd):
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        lines = result.stderr.strip().splitlines()
        raise RuntimeError(f"{label} failed: {lines[-1] if lines else result.returncode}")
    return result.stdout.strip()


def require_episode(ep):
    if not (ROOT / "episodes" / ep / "episode.json").exists():
        raise ValueError(f"No episode {ep}.")


def now():
    return datetime.now(timezone.utc).replace(microsecond=0)


def approve(episodes, when):
    """Check everything that can be checked now, so a mistake is answered in minutes, then dispatch publish.yml."""
    for ep in episodes:
        require_episode(ep)
    if len(episodes) > 1 and when:
        raise ValueError("A time or 'now' works with one episode. A batch always uses the recommended slots.")
    rules = schedule.load_rules()
    if when and when != "now":
        timed = schedule.parse_when(when, rules, now())  # raises with a clear message for past or malformed times
        where = f"for {schedule.label(timed, rules)} ({rules['name']})"
    else:
        where = "now" if when else "at the recommended slots"
    command = ["gh", "workflow", "run", "publish.yml", "-f", f"episodes={' '.join(episodes)}"]
    run("publish dispatch", command + (["-f", f"when={when}"] if when else []))
    return f"{' '.join(episodes)} approved. Publishing {where}. I will confirm the times."


def reject(ep, note):
    require_episode(ep)
    url = run("issue", ["gh", "issue", "create", "--title", f"Rejected: {ep}", "--body", note or "No note."])
    return f"{ep} rejected. {url}"


def add_idea(text):
    run("git pull", ["git", *BOT, "pull", "--rebase"])
    with IDEAS.open("a", encoding="utf-8") as ideas:
        ideas.write(f"- {' '.join(text.split())}\n")
    run("git add", ["git", "add", IDEAS.name])
    run("git commit", ["git", *BOT, "commit", "-m", "chore: add idea from Telegram"])
    run("git push", ["git", "push"])
    return "Saved to ideas.md."


def autopost_change(change, message):
    run("git pull", ["git", *BOT, "pull", "--rebase"])
    state = autopost.load()
    answer = change(state)
    autopost.save(state)
    autopost.commit(message)
    return answer


def hold(ep):
    def change(state):
        autopost.hold(state, ep)
        return f"{ep} held. It won't auto-post; send 'approve {ep}' when you want it out."
    return autopost_change(change, f"chore: hold {ep}")


def toggle(kind):
    def change(state):
        state["paused"] = kind == "pause"
        return "Auto-posting paused. Nothing goes out until 'resume'." if kind == "pause" else "Auto-posting resumed."
    return autopost_change(change, f"chore: {kind} auto-posting")


def post_due(chat):
    """Publish every queued auto-post whose hold window has passed (one dispatch per episode, 'now')."""
    if not autopost.due(autopost.load(), now()):
        return
    # The checkout is minutes old by now (the self-check runs first). Decide on the newest state, so an episode
    # another run already posted, held or paused is not dispatched again.
    run("git pull", ["git", *BOT, "pull", "--rebase"])
    state = autopost.load()
    for ep in autopost.due(state, now()):
        try:
            run("publish dispatch", ["gh", "workflow", "run", "publish.yml", "-f", f"episodes={ep}", "-f", "when=now"])
        except RuntimeError as err:
            reply(chat, f"{ep} auto-post failed to start: {err}")
            continue
        autopost.mark_posted(state, ep, now())
        autopost.save(state)
        autopost.commit(f"chore: auto-post {ep}")
        reply(chat, f"{ep} hold window passed: publishing now. I will confirm the times.")


def handle(text):
    kind, arg, note = classify(text)
    if kind == "hold":
        return hold(arg)
    if kind in ("pause", "resume"):
        return toggle(kind)
    if kind == "approve":
        return approve(*arg)
    if kind == "reject":
        return reject(arg, note)
    if kind == "idea":
        return add_idea(arg)
    return USAGE


def split_message(text, limit=MESSAGE_LIMIT):
    """Cut at line ends so each part fits Telegram's cap; a single longer line is cut hard."""
    parts, current = [], ""
    for line in text.split("\n"):
        while len(line) > limit:
            if current:
                parts.append(current)
                current = ""
            parts.append(line[:limit])
            line = line[limit:]
        if current and len(current) + 1 + len(line) > limit:
            parts.append(current)
            current = line
        else:
            current = f"{current}\n{line}" if current else line
    return [*parts, current] if current or not parts else parts


def reply(chat, text):
    """A reply that cannot be sent must not stop the run: the work is done, and a retry would repeat it."""
    for part in split_message(text):
        try:
            api("sendMessage", chat_id=chat, text=part, disable_web_page_preview="true")
        except RuntimeError as err:
            print(err, file=sys.stderr)


def main():
    build.load_env()
    chat = os.environ["TELEGRAM_CHAT_ID"].strip()
    updates = api("getUpdates", timeout=0, allowed_updates=json.dumps(["message"]))
    approved = set()  # "approve ep02 now" sent twice before one poll: dispatch once, answer the repeat
    for update in updates:
        message = update.get("message") or {}
        text = message.get("text")
        if str(message.get("chat", {}).get("id")) != chat or not text:
            continue
        kind, arg, _ = classify(text)
        if kind == "approve" and set(arg[0]) <= approved:
            reply(chat, f"{' '.join(arg[0])} already approved a moment ago; ignoring the repeat.")
            continue
        try:
            answer = handle(text)
            if kind == "approve" and answer.endswith("I will confirm the times."):
                approved.update(arg[0])
        except Exception as err:  # one bad message must not block the rest; the user sees the reason
            answer = f"Failed: {err}"
        reply(chat, answer)
    if updates:
        api("getUpdates", offset=updates[-1]["update_id"] + 1, limit=1, timeout=0)
    post_due(chat)  # after the messages, so a 'hold' or 'pause' sent in this window wins
    print(f"polled {len(updates)} update(s)")


if __name__ == "__main__":
    main()
