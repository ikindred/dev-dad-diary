"""Self-check for scenes.py: the shape and validation of every scene type. Run: python3 tests/test_scenes.py"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import motions  # noqa: E402
import scenes  # noqa: E402

DEMO = json.loads((ROOT / "episodes/_demo/episode.json").read_text(encoding="utf-8"))
BY_ID = {s["id"]: s for s in DEMO["scenes"]}


def errors(scene, **changes):
    scene = {**copy.deepcopy(scene), **changes}
    return scenes.validate(scene)


def mentions(found, *needles):
    return any(all(n in e for n in needles) for e in found)


def test_every_scene_of_the_demo_episode_is_valid_and_all_four_new_types_are_covered():
    assert {s["type"] for s in DEMO["scenes"]} >= {"list", "quote", "compare", "stat"}
    for scene in DEMO["scenes"]:
        assert scenes.validate(scene) == [], scene["id"]


def test_missing_required_keys_are_named():
    for type_ in ("list", "quote", "compare", "stat"):
        bare = {"id": "x", "type": type_, "captions": ["a"]}
        found = scenes.validate(bare)
        assert len(found) == 1 and "missing" in found[0] and "scene x" in found[0], (type_, found)
    assert mentions(scenes.validate({"id": "x", "type": "quote", "captions": ["a"], "quote": "q"}), "quoteAt")


def test_list_rules():
    scene = BY_ID["list"]
    assert mentions(errors(scene, items=scene["items"][:1]), "items", "2 to 5")
    assert mentions(errors(scene, items=scene["items"] * 2), "items", "2 to 5")
    assert mentions(errors(scene, items=["plain text"] * 2), "items[0]", "object")
    long_text = [{**scene["items"][0], "text": "x" * 31}, scene["items"][1]]
    assert mentions(errors(scene, items=long_text), "items[0].text", "31 characters", "limit is 30")
    no_at = [{"text": "a"}, scene["items"][1]]
    assert mentions(errors(scene, items=no_at), "items[0].at", "missing")
    assert mentions(errors(scene, headline="  "), "headline", "non-empty")


def test_quote_rules():
    scene = BY_ID["quote"]
    assert mentions(errors(scene, quote="x" * 111), "quote", "111 characters", "limit is 110")
    assert mentions(errors(scene, by=""), "by", "non-empty")
    assert mentions(errors(scene, label="x" * 25), "label", "limit is 24")
    without = {k: v for k, v in scene.items() if k != "label"}
    assert scenes.validate(without) == []


def test_compare_rules():
    scene = BY_ID["compare"]
    assert mentions(errors(scene, left="Before"), "left", "object")
    assert mentions(errors(scene, left={**scene["left"], "title": "x" * 15}), "left.title", "limit is 14")
    assert mentions(errors(scene, right={**scene["right"], "items": []}), "right.items", "1 to 4")
    assert mentions(errors(scene, right={**scene["right"], "items": ["a"] * 5}), "right.items", "1 to 4")
    assert mentions(errors(scene, left={**scene["left"], "items": ["x" * 31]}), "left.items[0]", "limit is 30")
    assert mentions(errors(scene, left={k: v for k, v in scene["left"].items() if k != "at"}), "left.at", "missing")
    without_vs = {k: v for k, v in scene.items() if k != "vsAt"}
    assert scenes.validate(without_vs) == []  # vsAt is optional


def test_stat_rules():
    scene = BY_ID["stat"]
    assert mentions(errors(scene, value=-1), "value", "number")
    assert mentions(errors(scene, value=True), "value", "number")
    assert mentions(errors(scene, value="123456789"), "value", "limit is 8")
    assert mentions(errors(scene, label=""), "label", "non-empty")
    assert mentions(errors(scene, suffix="too long"), "suffix", "limit is 4")
    assert errors(scene, value="2:58") == [] and errors(scene, value=7) == []


def test_beats_are_checked_for_every_type_against_the_caption_count():
    scene = BY_ID["list"]
    bad_index = copy.deepcopy(scene["items"])
    bad_index[0]["at"] = "c9"
    assert mentions(errors(scene, items=bad_index), "items[0].at", "'c9'", "caption 9", "c0..c5")
    bad_format = copy.deepcopy(scene["items"])
    bad_format[0]["at"] = "second 3"
    assert mentions(errors(scene, items=bad_format), "items[0].at", "not a beat")
    negative = copy.deepcopy(scene["items"])
    negative[0]["at"] = -1
    assert mentions(errors(scene, items=negative), "cannot be before")
    assert errors(BY_ID["stat"], valueAt="c2+0.5") == [] and errors(BY_ID["stat"], valueAt=1.5) == []
    assert mentions(errors(BY_ID["quote"], byAt="c7"), "byAt", "c0..c4")
    # the original types get the same check
    assert mentions(errors(BY_ID["cta"], subAt="c8"), "subAt", "caption 8")


def test_every_scene_example_in_the_readme_is_valid():
    import re
    blocks = re.findall(r"```json\n(.*?)\n```", (ROOT / "README.md").read_text(encoding="utf-8"), re.S)
    examples = [json.loads(b) for b in blocks if b.lstrip().startswith('{"id"')]
    assert {e["type"] for e in examples} == set(scenes.SCENE_TYPES)
    for example in examples:
        assert scenes.validate(example) == [], example["id"]


def test_clip_rules_apply_to_every_type():
    stat = BY_ID["stat"]
    assert errors(stat, clips=[{"file": "thermo.mp4", "at": "c1", "endAt": "c2", "place": "full", "from": 0.5}]) == []
    assert errors(stat, clips=[{"file": "a.webm"}]) == []
    text = " | ".join(errors(stat, clips=[{"file": "thermo.gif", "place": "side", "from": -1, "size": 2, "at": "c9"}]))
    for part in ("clips[0].file", "clips[0].place", "clips[0].from", "unknown keys ['size']", "clips[0].at"):
        assert part in text, part
    assert any("1 to 3 clips" in e for e in errors(stat, clips=[{"file": "a.mp4"}] * 4))
    assert any("1 to 3 clips" in e for e in errors(stat, clips={"file": "a.mp4"}))


def test_new_types_and_look_names():
    code = {"id": "dev", "type": "code", "headline": "x", "captions": ["a", "b"], "lines": ["const a = 1;", ""], "linesAt": 0}
    assert scenes.validate(code) == []
    bad = scenes.validate({**code, "lines": ["x" * 39], "highlights": [{"line": 5, "at": "c1"}], "motion": "wobble", "bg": "neon"})
    text = " | ".join(bad)
    for part in ("lines", "highlights[0]", "motion", "bg"):
        assert part in text, part
    steps = {"id": "s", "type": "steps", "headline": "x", "captions": ["a"], "steps": [{"text": "A", "at": "c0"}, {"text": "B", "sub": "b", "at": 1}]}
    assert scenes.validate(steps) == []
    assert any("26" in e for e in scenes.validate({**steps, "steps": [{"text": "x" * 27, "at": 0}, {"text": "B", "at": 1}]}))
    chart = {"id": "c", "type": "chart", "headline": "x", "captions": ["a"], "bars": [{"label": "Mon", "value": 4, "at": 0}, {"label": "Tue", "value": 0, "at": "c0"}], "highlight": 0}
    assert scenes.validate(chart) == []
    assert any("highlight" in e for e in scenes.validate({**chart, "highlight": 2}))
    assert any("above 0" in e for e in scenes.validate({**chart, "bars": [{"label": "a", "value": 0, "at": 0}, {"label": "b", "value": 0, "at": 0}]}))
    assert scenes.validate({**chart, "transition": "sweep", "motion": "drop", "bg": "tape"}) == []


def test_props_and_hook_output():
    hook = {"id": "hook", "type": "hook", "headline": "x", "command": "a()", "captions": ["a", "b", "c"], "termAt": 0, "typeAt": "c1",
            "output": "expires in 1:59:59", "outputAt": "c2", "props": [{"kind": "clock", "label": "3:00 am", "at": "c1"}]}
    assert scenes.validate(hook) == []
    text = " | ".join(scenes.validate({**hook, "output": "x" * 29, "props": [{"kind": "rocket", "at": 0}, {"kind": "clock", "at": "c1", "place": "left"},
                                                                          {"kind": "source", "at": "c9"}]}))
    for part in ("output", "props[0]", "props[1].place", "props[2].name", "props[2].at"):
        assert part in text, part
    assert any("outputAt" in e for e in scenes.validate({k: v for k, v in hook.items() if k != "outputAt"}))




CHAT = {"id": "prompt", "type": "chat", "headline": "So I asked the _AI_", "captions": ["a", "b", "c"],
        "prompt": ["Write a 2-min bedtime story.", "", "Hero: Mika + her toy Dino."], "promptAt": "c0",
        "reply": ["Mika & the Dino"], "replyAt": "c2"}


def test_chat_scene_is_valid_and_its_limits_hold():
    assert scenes.validate(copy.deepcopy(CHAT)) == []
    assert mentions(errors(CHAT, prompt=["x" * 35]), "prompt[0]", "limit is 34")
    assert mentions(errors(CHAT, prompt=["a"] * 8), "prompt", "1 to 7")
    assert mentions(errors(CHAT, reply=[""]), "reply[0]", "non-empty")
    assert mentions(errors(CHAT, app="x" * 21), "app")
    no_reply = {k: v for k, v in CHAT.items() if k != "reply"}
    assert mentions(scenes.validate(no_reply), "replyAt", "no reply")
    missing_at = {k: v for k, v in CHAT.items() if k != "replyAt"}
    assert mentions(scenes.validate(missing_at), "replyAt", "missing")
    assert mentions(errors(CHAT, replyAt="c9"), "replyAt", "caption 9")


def test_character_clip_places_are_accepted():
    for place in ("char-l", "char-c", "char-r"):
        assert errors(CHAT, clips=[{"file": "clawd-think.webm", "at": 0.2, "place": place}]) == []
    assert mentions(errors(CHAT, clips=[{"file": "clawd-think.webm", "place": "char-x"}]), "place")


def test_sample_scene_types_are_valid_in_the_adh_episode_and_keep_their_limits():
    adh = json.loads((ROOT / "episodes/_adh01/episode.json").read_text(encoding="utf-8"))
    by = {s["type"]: s for s in adh["scenes"]}
    assert set(by) == {"title", "counter", "chat", "storybook", "payoff", "outro"}
    for scene in adh["scenes"]:
        assert scenes.validate(scene) == [], scene["id"]
    assert mentions(errors(by["title"], lines=["x" * 17]), "lines[0]", "limit is 16")
    assert mentions(errors(by["counter"], clock={"from": "late", "minutes": 5}), "clock")
    assert mentions(errors(by["storybook"], art="cat"), "art")
    assert mentions(errors(by["payoff"], value="six"), "value")
    assert mentions(errors(by["outro"], cards=[]), "cards", "1 to 2")
    clip = by["chat"]["clips"][0]
    assert mentions(errors(by["chat"], clips=[{**clip, "x": 2000}]), "x")
    assert mentions(errors(by["chat"], clips=[{**clip, "place": "card"}]), "x")


def test_battery_people_must_say_how_they_are_drawn():
    scene = {"id": "tired", "type": "battery", "captions": ["a"],
             "people": [{"name": "DAD", "look": "man"}, {"name": "MOM", "look": "woman"}]}
    assert scenes.validate(scene) == []
    assert mentions(errors(scene, people=[{"name": "MOM"}]), "people[0].look", "required")
    assert mentions(errors(scene, people=[{"name": "MOM", "look": "mom"}]), "people[0].look")


def test_sheetsnap_reports_a_bad_sort_instead_of_crashing():
    rows = [{"name": "A", "due": "Dec 1", "sort": 1}, {"name": "B", "due": "Dec 2"}, {"name": "C", "due": "Dec 3", "sort": "2"}]
    found = scenes.validate({"id": "s", "type": "sheetsnap", "captions": ["a"], "title": "Tracker", "rows": rows})
    assert mentions(found, "rows[1].sort") and mentions(found, "rows[2].sort")


def test_every_scene_type_says_which_motions_need_a_sound():
    """A new component author has to decide: add its SOUND_MOTIONS entry (an empty list means nothing moves)."""
    missing = sorted(set(scenes.SCENE_TYPES) - set(motions.SOUND_MOTIONS))
    assert not missing, f"no motions.SOUND_MOTIONS entry for {missing}"
    assert not set(motions.SOUND_MOTIONS) - set(scenes.SCENE_TYPES)
    for name, entry in motions.SOUND_MOTIONS.items():
        for m in entry:
            assert m["kind"] in motions.KINDS and m["el"] and callable(m["when"]), name


def test_every_motion_timing_runs_on_every_real_scene():
    """Each when() evaluates on every scene of every episode, at a short and a long scene length, and stays in range.
    Caption anchors ("c1+0.3") stand in as a number here, the way the build resolves them."""
    def numeric(node, at):
        if isinstance(node, dict):
            return {k: at if isinstance(v, str) and (k == "at" or k.endswith("At")) else numeric(v, at) for k, v in node.items()}
        return [numeric(v, at) for v in node] if isinstance(node, list) else node

    for path in sorted(ROOT.glob("episodes/*/episode.json")):
        for scene in json.loads(path.read_text(encoding="utf-8"))["scenes"]:
            for length in (3.0, 12.0):
                s = numeric(scene, length * 0.4)
                for m in motions.SOUND_MOTIONS[scene["type"]]:
                    for a, b, x in motions.windows(m, s, length):
                        assert -0.5 <= a <= b and a <= length + 2, (path.parent.name, scene["id"], m["kind"], a, b)


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
