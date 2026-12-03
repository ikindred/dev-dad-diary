#!/usr/bin/env python3
"""Poll Telegram for replies. Run by .github/workflows/poll.yml every 10 minutes.

  approve epNN        dispatch publish.yml for epNN
  reject epNN: note   open a GitHub issue carrying the note
  anything else       append to ideas.md and push it

Only messages from TELEGRAM_CHAT_ID are read. Needs TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID and, for approve and
reject, an authenticated `gh` (GH_TOKEN in CI).

State lives in Telegram: it keeps updates until a getUpdates call passes an offset past them. A run confirms
only after handling, so a crash re-reads the messages. Handling is therefore at-least-once: publish.yml must
ignore a repeated approve.
"""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import build

ROOT = Path(__file__).resolve().parent
IDEAS = ROOT / "ideas.md"
MESSAGE_LIMIT = 4000  # Telegram caps a message at 4096 characters
USAGE = 'Say "approve epNN" or "reject epNN: note". Anything else is saved to ideas.md.'
COMMAND_WORD = re.compile(r"^/?(approve|reject)\b", re.I)
COMMAND = re.compile(r"^/?(approve|reject)(?:@\w+)?\s+(ep\d{2,})(?:\s*:\s*(.*))?$", re.I | re.S)
BOT = ["-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com"]


def api(method, **params):
    """Call the Telegram Bot API. Errors name the method only: the URL holds the bot token."""
    url = f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{method}"
    try:
        with urllib.request.urlopen(url, urllib.parse.urlencode(params).encode(), timeout=30) as response:
            body = json.load(response)
    except urllib.error.HTTPError as err:
        raise RuntimeError(f"telegram {method}: HTTP {err.code}") from None
    except (urllib.error.URLError, TimeoutError, ValueError) as err:
        raise RuntimeError(f"telegram {method}: {type(err).__name__}") from None
    if not body.get("ok"):
        raise RuntimeError(f"telegram {method}: {body.get('description')}")
    return body["result"]


def classify(text):
    """-> (kind, arg, note): ("approve", "ep01", note), ("reject", "ep01", note), ("usage", None, None) or ("idea", text, None)."""
    text = text.strip()
    match = COMMAND.match(text)
    if match:
        return match.group(1).lower(), match.group(2).lower(), (match.group(3) or "").strip()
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


def approve(ep):
    require_episode(ep)
    run("publish dispatch", ["gh", "workflow", "run", "publish.yml", "-f", f"episode={ep}"])
    return f"{ep} approved. Publishing."


def reject(ep, note):
    require_episode(ep)
    url = run("issue", ["gh", "issue", "create", "--title", f"Rejected: {ep}", "--body", note or "No note."])
    return f"{ep} rejected. {url}"


def add_idea(text):
    run("git pull", ["git", "pull", "--rebase"])
    with IDEAS.open("a", encoding="utf-8") as ideas:
        ideas.write(f"- {' '.join(text.split())}\n")
    run("git add", ["git", "add", IDEAS.name])
    run("git commit", ["git", *BOT, "commit", "-m", "chore: add idea from Telegram"])
    run("git push", ["git", "push"])
    return "Saved to ideas.md."


def handle(text):
    kind, arg, note = classify(text)
    if kind == "approve":
        return approve(arg)
    if kind == "reject":
        return reject(arg, note)
    if kind == "idea":
        return add_idea(arg)
    return USAGE


def reply(chat, text):
    """A reply that cannot be sent must not stop the run: the work is done, and a retry would repeat it."""
    try:
        api("sendMessage", chat_id=chat, text=text[:MESSAGE_LIMIT], disable_web_page_preview="true")
    except RuntimeError as err:
        print(err, file=sys.stderr)


def main():
    build.load_env()
    chat = os.environ["TELEGRAM_CHAT_ID"].strip()
    updates = api("getUpdates", timeout=0, allowed_updates=json.dumps(["message"]))
    for update in updates:
        message = update.get("message") or {}
        text = message.get("text")
        if str(message.get("chat", {}).get("id")) != chat or not text:
            continue
        try:
            answer = handle(text)
        except Exception as err:  # one bad message must not block the rest; the user sees the reason
            answer = f"Failed: {err}"
        reply(chat, answer)
    if updates:
        api("getUpdates", offset=updates[-1]["update_id"] + 1, limit=1, timeout=0)
    print(f"polled {len(updates)} update(s)")


if __name__ == "__main__":
    main()
