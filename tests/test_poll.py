"""Self-check for poll.py. Run: python3 tests/test_poll.py"""
import os
import stat
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["TELEGRAM_BOT_TOKEN"] = "123456:SECRET-TOKEN"
os.environ["TELEGRAM_CHAT_ID"] = "42"
import poll  # noqa: E402
import schedule  # noqa: E402
import support  # noqa: E402

CHAT = 42
NOW = datetime(2026, 12, 3, 22, 0, tzinfo=timezone.utc)  # Fri Dec 4, 6:00 AM in Manila
DISPATCH = ["gh", "workflow", "run", "publish.yml"]


def update(update_id, text, chat=CHAT):
    return {"update_id": update_id, "message": {"chat": {"id": chat}, "text": text}}


class Fake:
    """Replaces the Telegram API, subprocess runner, clock, episode folders and ideas file for one scenario."""

    def __init__(self, updates):
        self.updates, self.calls, self.sent, self.fail_send = updates, [], [], False
        self.real = (poll.api, poll.run, poll.IDEAS, poll.ROOT, poll.now, schedule.RULES_FILE)
        schedule.RULES_FILE = support.rules_file()  # pinned rules, not the live schedule.json
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        for ep in ("ep01", "ep02", "ep03"):
            (base / "episodes" / ep).mkdir(parents=True)
            (base / "episodes" / ep / "episode.json").write_text("{}")
        poll.ROOT, poll.IDEAS, poll.now = base, base / "ideas.md", lambda: NOW

        def api(method, **params):
            if method == "getUpdates" and "offset" not in params:
                return self.updates
            if method == "sendMessage":
                if self.fail_send:
                    raise RuntimeError("telegram sendMessage: HTTP 500")
                self.sent.append(params["text"])
            self.calls.append((method, params))
            return []

        poll.api = api
        poll.run = lambda label, cmd: self.calls.append((label, cmd)) or "https://github.com/x/y/issues/1"

    def done(self):
        poll.api, poll.run, poll.IDEAS, poll.ROOT, poll.now, schedule.RULES_FILE = self.real
        self.tmp.cleanup()

    def confirmed(self):
        return [p["offset"] for m, p in self.calls if m == "getUpdates"]

    def commands(self):
        return [c for label, c in self.calls if isinstance(c, list)]


def polled(updates, fail_send=False):
    fake = Fake(updates)
    fake.fail_send = fail_send
    try:
        poll.main()
        ideas = poll.IDEAS.read_text() if poll.IDEAS.exists() else ""
        return fake, ideas
    finally:
        fake.done()


def answer(text):
    """Run one message through poll.main; -> (the single reply, the gh commands run)."""
    fake, _ = polled([update(1, text)])
    return fake.sent[0], fake.commands()


def test_classify_commands_and_ideas():
    assert poll.classify("approve ep01") == ("approve", (("ep01",), None), "")
    assert poll.classify("  /Approve@dad_bot EP02 ") == ("approve", (("ep02",), None), "")
    assert poll.classify("reject ep01: hook too slow\nfix it") == ("reject", "ep01", "hook too slow\nfix it")
    assert poll.classify("reject ep01") == ("reject", "ep01", "")
    assert poll.classify("episode about code review") == ("idea", "episode about code review", None)


def test_classify_approve_now_time_and_batch_forms():
    assert poll.classify("approve ep01 now")[1] == (("ep01",), "now")
    assert poll.classify("approve ep01 NOW")[1] == (("ep01",), "now")
    assert poll.classify("approve ep01 2026-12-10 18:30")[1] == (("ep01",), "2026-12-10 18:30")
    assert poll.classify("approve ep01 2026-12-10T18:30")[1] == (("ep01",), "2026-12-10T18:30")
    assert poll.classify("approve ep02 ep03 ep04")[1] == (("ep02", "ep03", "ep04"), None)
    assert poll.classify("approve ep02 ep02 ep03")[1] == (("ep02", "ep03"), None)


def test_command_word_with_trailing_text_is_usage_not_an_idea():
    for typo in ("approve ep01 thanks", "approve it", "approve", "approve ep01 18:30", "approve ep01 now please", "reject it"):
        assert poll.classify(typo)[0] == "usage", typo
    assert poll.classify("approved by mom")[0] == "idea"


def test_usage_lists_every_command_format():
    text, commands = answer("approve ep01 thanks")
    assert commands == []
    for fragment in ("approve epNN  (", "approve epNN now", "approve epNN YYYY-MM-DD HH:mm", "approve epNN epMM", "reject epNN: note"):
        assert fragment in text, fragment


def test_approve_dispatches_publish_with_recommended_slots():
    text, commands = answer("approve ep01")
    assert commands == [DISPATCH + ["-f", "episodes=ep01"]]
    assert text == "ep01 approved. Publishing at the recommended slots. I will confirm the times."


def test_approve_now_dispatches_with_when_now():
    text, commands = answer("approve ep01 now")
    assert commands == [DISPATCH + ["-f", "episodes=ep01", "-f", "when=now"]]
    assert text == "ep01 approved. Publishing now. I will confirm the times."


def test_approve_with_a_future_manila_time_dispatches_it_and_echoes_the_local_time():
    text, commands = answer("approve ep01 2026-12-10 18:30")
    assert commands == [DISPATCH + ["-f", "episodes=ep01", "-f", "when=2026-12-10 18:30"]]
    assert "for Thu Dec 10, 6:30 PM (Asia/Manila)" in text


def test_approve_with_a_past_time_is_rejected_clearly_and_dispatches_nothing():
    text, commands = answer("approve ep01 2026-12-03 18:00")
    assert commands == []
    assert text == "Failed: Thu Dec 3, 6:00 PM is in the past. Now is Fri Dec 4, 6:00 AM (Asia/Manila)."


def test_approve_with_an_impossible_time_is_rejected_clearly():
    text, commands = answer("approve ep01 2026-13-40 10:00")
    assert commands == [] and text == "Failed: 2026-13-40 10:00 is not a real date and time."


def test_batch_is_one_dispatch_with_every_episode():
    text, commands = answer("approve ep02 ep03")
    assert commands == [DISPATCH + ["-f", "episodes=ep02 ep03"]]
    assert text.startswith("ep02 ep03 approved.")


def test_batch_with_a_time_or_now_is_refused():
    for message in ("approve ep02 ep03 now", "approve ep02 ep03 2026-12-10 18:30"):
        text, commands = answer(message)
        assert commands == [] and "works with one episode" in text, message


def test_one_unknown_episode_in_a_batch_dispatches_nothing():
    text, commands = answer("approve ep01 ep99")
    assert commands == [] and text == "Failed: No episode ep99."


def test_approve_unknown_episode_dispatches_nothing():
    text, commands = answer("approve ep99")
    assert commands == [] and text == "Failed: No episode ep99."


def test_reject_opens_an_issue_with_the_note():
    fake, _ = polled([update(7, "reject ep01: hook too slow")])
    cmd = fake.commands()[0]
    assert cmd[:3] == ["gh", "issue", "create"] and "hook too slow" in cmd
    assert fake.sent == ["ep01 rejected. https://github.com/x/y/issues/1"]


def test_reject_unknown_episode_opens_no_issue():
    text, commands = answer("reject ep99: nope")
    assert commands == [] and text == "Failed: No episode ep99."


# --- the reject path through the real subprocess runner, with a stand-in `gh` on PATH ---------------------------

class FakeGh:
    """A `gh` executable that records its arguments (NUL separated) and prints a URL, or fails when asked."""

    def __init__(self, fail=False):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.args_file = self.dir / "args"
        if fail:
            body = 'echo "gh: HTTP 403: Resource not accessible by integration" >&2\nexit 1'
        else:
            body = 'echo "https://github.com/ikindred/dev-dad-diary/issues/7"'
        script = self.dir / "gh"
        script.write_text(f'#!/bin/sh\nprintf "%s\\0" "$@" > "{self.args_file}"\n{body}\n')
        script.chmod(script.stat().st_mode | stat.S_IEXEC)
        self.old_path = os.environ["PATH"]
        os.environ["PATH"] = f"{self.dir}{os.pathsep}{self.old_path}"

    def args(self):
        return self.args_file.read_text().split("\0")[:-1] if self.args_file.exists() else None

    def close(self):
        os.environ["PATH"] = self.old_path
        self.tmp.cleanup()


def test_reject_runs_gh_issue_create_for_real_with_title_and_note_as_single_arguments():
    gh = FakeGh()
    try:
        reply = poll.handle("reject ep01: hook too slow, it's \"bad\" $(whoami) --flag\nsecond line")  # real poll.run, real ep01
        args = gh.args()
    finally:
        gh.close()
    assert args == ["issue", "create", "--title", "Rejected: ep01", "--body", "hook too slow, it's \"bad\" $(whoami) --flag\nsecond line"]
    assert reply == "ep01 rejected. https://github.com/ikindred/dev-dad-diary/issues/7"


def test_reject_without_a_note_still_opens_an_issue():
    gh = FakeGh()
    try:
        poll.handle("reject ep01")
        args = gh.args()
    finally:
        gh.close()
    assert args[:4] == ["issue", "create", "--title", "Rejected: ep01"] and args[-1] == "No note."


def test_reject_reports_a_gh_failure_instead_of_claiming_success():
    gh = FakeGh(fail=True)
    try:
        poll.handle("reject ep01: nope")
    except RuntimeError as err:
        assert "issue failed" in str(err) and "HTTP 403" in str(err)
    else:
        raise AssertionError("a failing gh must raise")
    finally:
        gh.close()


def test_idea_is_appended_as_one_line_and_pushed():
    fake, ideas = polled([update(7, "dad joke\nabout   merge conflicts")])
    assert ideas == "- dad joke about merge conflicts\n"
    assert ["git", "push"] in fake.commands()
    assert fake.sent == ["Saved to ideas.md."]


def test_other_chats_and_non_text_are_ignored_but_confirmed():
    stranger = update(7, "approve ep01", chat=999)
    photo = {"update_id": 8, "message": {"chat": {"id": CHAT}}}
    fake, ideas = polled([stranger, photo])
    assert fake.commands() == [] and fake.sent == [] and ideas == ""
    assert fake.confirmed() == [9]


def test_confirms_past_the_last_update_only_when_there_are_updates():
    assert polled([update(5, "a"), update(9, "b")])[0].confirmed() == [10]
    assert polled([])[0].confirmed() == []


def test_one_failing_message_does_not_block_the_next():
    fake, ideas = polled([update(1, "approve ep99"), update(2, "an idea")])
    assert fake.sent[0].startswith("Failed:") and fake.sent[1] == "Saved to ideas.md."
    assert fake.confirmed() == [3]


def test_unsendable_reply_still_confirms_so_the_work_is_not_repeated():
    fake, _ = polled([update(1, "approve ep01")], fail_send=True)
    assert fake.confirmed() == [2]


def test_long_replies_are_split_at_line_ends_under_the_telegram_cap():
    lines = [f"line {i} " + "x" * 90 for i in range(120)]  # about 12 000 characters
    parts = poll.split_message("\n".join(lines))
    assert len(parts) == 3 and all(len(p) <= poll.MESSAGE_LIMIT for p in parts)
    assert "\n".join(parts) == "\n".join(lines)
    assert poll.split_message("short") == ["short"]
    assert [len(p) for p in poll.split_message("y" * 9000)] == [4000, 4000, 1000]


def test_reply_sends_every_part():
    fake = Fake([])
    try:
        poll.reply("42", "\n".join(["z" * 1000] * 9))
        sent = fake.sent
    finally:
        fake.done()
    assert len(sent) == 3 and all(len(part) <= poll.MESSAGE_LIMIT for part in sent)


def test_api_error_never_contains_the_bot_token():
    def boom(*_args, **_kwargs):
        raise urllib.error.HTTPError("https://api.telegram.org/bot123456:SECRET-TOKEN/getUpdates", 401, "x", {}, None)

    real = urllib.request.urlopen
    urllib.request.urlopen = boom
    try:
        poll.api("getUpdates")
    except RuntimeError as err:
        assert "SECRET-TOKEN" not in str(err) and err.__cause__ is None and err.__suppress_context__
    else:
        raise AssertionError("api() should raise")
    finally:
        urllib.request.urlopen = real


def test_an_approve_repeated_in_one_poll_dispatches_once():
    sent, dispatched = [], []
    msgs = [{"update_id": i, "message": {"chat": {"id": 7}, "text": t}} for i, t in enumerate(["Approve ep01 now", "approve ep01 now"])]
    saved = (poll.api, poll.reply, poll.run, poll.build.load_env, os.environ.get("TELEGRAM_CHAT_ID"))
    saved_auto = (poll.autopost.STATE, poll.autopost.commit)
    tmp = tempfile.TemporaryDirectory()  # never touch the real state/autopost.json or run git (ep103 lesson)
    poll.autopost.STATE = Path(tmp.name) / "autopost.json"
    poll.autopost.commit = lambda message: None
    poll.api = lambda method, **kw: msgs if "allowed_updates" in kw else []
    poll.reply = lambda chat, text: sent.append(text)
    poll.run = lambda label, cmd: dispatched.append(cmd)
    poll.build.load_env = lambda: None
    os.environ["TELEGRAM_CHAT_ID"] = "7"
    try:
        poll.main()
    finally:
        poll.api, poll.reply, poll.run, poll.build.load_env = saved[:4]
        poll.autopost.STATE, poll.autopost.commit = saved_auto
        tmp.cleanup()
        if saved[4] is None: os.environ.pop("TELEGRAM_CHAT_ID")
        else: os.environ["TELEGRAM_CHAT_ID"] = saved[4]
    assert len(dispatched) == 1, dispatched
    assert "ignoring the repeat" in sent[1]


def test_post_due_rereads_the_state_after_a_pull_so_a_posted_episode_is_not_dispatched_again():
    """2026-12-25: a poll queued behind another still saw ep138 as queued, dispatched it twice and hit a conflict."""
    dispatched = []
    saved = (poll.run, poll.reply, poll.now, poll.autopost.STATE, poll.autopost.commit)
    queued = {"status": "queued", "due": "2026-12-03T21:00:00Z"}
    with tempfile.TemporaryDirectory() as tmp:
        poll.autopost.STATE = Path(tmp) / "autopost.json"
        poll.autopost.commit = lambda message: None
        poll.reply = lambda chat, text: None
        poll.now = lambda: NOW
        remote = {}

        def fake_run(label, cmd):
            if label == "git pull":
                poll.autopost.save(remote)
            else:
                dispatched.append(cmd)
        poll.run = fake_run
        try:
            for newer in ({"status": "posted"}, {"status": "held"}, {}):
                poll.autopost.save({"paused": False, "episodes": {"ep01": dict(queued)}})
                remote = {"paused": False, "episodes": {"ep01": {**queued, **newer}}}
                poll.post_due("42")
                assert len(dispatched) == (0 if newer else 1), (newer, dispatched)
            assert poll.autopost.load()["episodes"]["ep01"]["status"] == "posted"
        finally:
            poll.run, poll.reply, poll.now, poll.autopost.STATE, poll.autopost.commit = saved


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
