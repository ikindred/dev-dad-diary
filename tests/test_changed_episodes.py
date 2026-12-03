"""Self-check for scripts/changed-episodes.sh, the guard that keeps a locked episode out of the build.
Run: python3 tests/test_changed_episodes.py   (needs git, bash and jq; skipped without jq)"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "changed-episodes.sh"


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True, capture_output=True)


def write_episode(repo, ep, **fields):
    path = repo / "episodes" / ep / "episode.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"title": ep, **fields}))


def commit(repo, message):
    git(repo, "add", "-A")
    git(repo, "commit", "-m", message)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def selected(repo, before="", episode=""):
    out = repo / "github_output"
    out.unlink(missing_ok=True)  # the script appends, as GitHub's output file does
    env = {**os.environ, "BEFORE": before, "INPUT": episode, "GITHUB_OUTPUT": str(out)}
    result = subprocess.run(["bash", str(SCRIPT)], cwd=repo, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    line = next(l for l in out.read_text().splitlines() if l.startswith("episodes="))
    return json.loads(line.removeprefix("episodes=")), result.stdout


def make_repo(tmp):
    repo = Path(tmp)
    git(repo, "init", "-q", "-b", "main")
    write_episode(repo, "ep01", locked=True, caption="old")
    write_episode(repo, "ep02")
    return repo, commit(repo, "base")


def test_editing_a_locked_episode_builds_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        repo, base = make_repo(tmp)
        write_episode(repo, "ep01", locked=True, caption="new text")
        commit(repo, "touch ep01")
        episodes, log = selected(repo, before=base)
        assert episodes == [] and "skipping ep01: locked" in log


def test_unlocked_episode_still_builds_and_locked_one_is_dropped_from_the_same_push():
    with tempfile.TemporaryDirectory() as tmp:
        repo, base = make_repo(tmp)
        write_episode(repo, "ep01", locked=True, caption="new text")
        write_episode(repo, "ep02", caption="edited")
        write_episode(repo, "ep03")
        commit(repo, "touch several")
        assert selected(repo, before=base)[0] == ["ep02", "ep03"]


def test_unlocking_is_how_you_rebuild_on_purpose():
    with tempfile.TemporaryDirectory() as tmp:
        repo, base = make_repo(tmp)
        write_episode(repo, "ep01", locked=False)
        commit(repo, "unlock ep01")
        assert selected(repo, before=base)[0] == ["ep01"]


def test_manual_run_of_a_locked_episode_is_refused_too():
    with tempfile.TemporaryDirectory() as tmp:
        repo, _ = make_repo(tmp)
        assert selected(repo, episode="ep01")[0] == []
        assert selected(repo, episode="ep02")[0] == ["ep02"]


def test_first_push_without_a_usable_before_looks_at_the_head_commit():
    with tempfile.TemporaryDirectory() as tmp:
        repo, _ = make_repo(tmp)
        assert selected(repo, before="0" * 40)[0] == ["ep02"]


def test_underscore_scratch_episodes_are_never_built_on_push_or_by_hand():
    with tempfile.TemporaryDirectory() as tmp:
        repo, base = make_repo(tmp)
        write_episode(repo, "_demo", caption="demo")
        write_episode(repo, "ep03")
        commit(repo, "demo and ep03")
        episodes, log = selected(repo, before=base)
        assert episodes == ["ep03"] and "skipping _demo: local scratch" in log
        assert selected(repo, episode="_demo")[0] == []


def test_bad_episode_id_fails_the_job():
    with tempfile.TemporaryDirectory() as tmp:
        repo, _ = make_repo(tmp)
        env = {**os.environ, "BEFORE": "", "INPUT": "../x", "GITHUB_OUTPUT": str(repo / "out")}
        result = subprocess.run(["bash", str(SCRIPT)], cwd=repo, env=env, capture_output=True, text=True)
        assert result.returncode != 0


if __name__ == "__main__":
    if not shutil.which("jq"):
        sys.exit("skipped: jq not installed")
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
