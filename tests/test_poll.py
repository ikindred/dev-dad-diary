"""Self-check for poll.py. Run: python3 tests/test_poll.py"""
import os
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["TELEGRAM_BOT_TOKEN"] = "123456:SECRET-TOKEN"
os.environ["TELEGRAM_CHAT_ID"] = "42"
import poll  # noqa: E402

CHAT = 42


def update(update_id, text, chat=CHAT):
    return {"update_id": update_id, "message": {"chat": {"id": chat}, "text": text}}


class Fake:
    """Replaces the Telegram API, subprocess runner and ideas file for one scenario."""

    def __init__(self, updates):
        self.updates, self.calls, self.sent, self.fail_send = updates, [], [], False
        self.real = (poll.api, poll.run, poll.IDEAS)
        self.tmp = tempfile.TemporaryDirectory()
        poll.IDEAS = Path(self.tmp.name) / "ideas.md"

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
        poll.api, poll.run, poll.IDEAS = self.real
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


def test_classify_commands_and_ideas():
    assert poll.classify("approve ep01") == ("approve", "ep01", "")
    assert poll.classify("  /Approve@dad_bot EP02 ") == ("approve", "ep02", "")
    assert poll.classify("reject ep01: hook too slow\nfix it") == ("reject", "ep01", "hook too slow\nfix it")
    assert poll.classify("reject ep01") == ("reject", "ep01", "")
    assert poll.classify("episode about code review") == ("idea", "episode about code review", None)


def test_command_word_with_trailing_text_is_usage_not_an_idea():
    assert poll.classify("approve ep01 thanks")[0] == "usage"
    assert poll.classify("approve it")[0] == "usage"
    assert poll.classify("approved by mom")[0] == "idea"


def test_approve_dispatches_publish_for_an_existing_episode():
    fake, _ = polled([update(7, "approve ep01")])
    assert ["gh", "workflow", "run", "publish.yml", "-f", "episode=ep01"] in fake.commands()
    assert fake.sent == ["ep01 approved. Publishing."]


def test_approve_unknown_episode_dispatches_nothing():
    fake, _ = polled([update(7, "approve ep99")])
    assert fake.commands() == []
    assert fake.sent == ["Failed: No episode ep99."]


def test_reject_opens_an_issue_with_the_note():
    fake, _ = polled([update(7, "reject ep01: hook too slow")])
    cmd = fake.commands()[0]
    assert cmd[:3] == ["gh", "issue", "create"] and "hook too slow" in cmd
    assert fake.sent == ["ep01 rejected. https://github.com/x/y/issues/1"]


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


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
