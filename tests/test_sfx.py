"""Self-check for the motion sounds: scripts/sfx_from_beats.py cue trains and mix guard, the build's silent-motion
warning and the generated wavs. Run: python3 tests/test_sfx.py"""
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import build  # noqa: E402
import make_sfx  # noqa: E402
import sfx_from_beats as sfx  # noqa: E402


def film(scene_type, length=10.0, **fields):
    """A one-scene (source, resolved) pair, as build.resolve_episode would give it, with two captions."""
    source = {"scenes": [{"id": "a", "type": scene_type, "captions": ["one", "two"], **fields}]}
    resolved = {"scenes": [{**source["scenes"][0], "start": 0.0, "captions": [[0.2, 3.0, "one"], [3.5, 8.0, "two"]]}],
                "duration": length, "sfx": []}
    return source, resolved


def at(cue, resolved):
    return build.cue_time(cue[1], {s["id"]: s for s in resolved["scenes"]})


def most_at_once(cues, resolved):
    spans = [(at(c, resolved), at(c, resolved) + build.SFX_DURATION[c[0]]) for c in cues]
    return max(sum(1 for a, b in spans if a <= t < b) for t, _ in spans)


def test_a_countup_blips_at_most_once_a_step_rising_in_pitch_and_ends_on_a_ding():
    cues = sfx.train("countup", 0.0, 2.0, 24, "x")  # 0 -> 120 over 2 s, the template's 24 steps
    blips = [c for c in cues if c[0].startswith("count")]
    assert 12 <= len(blips) <= 24 and cues[-1][:2] == ("ding", 2.0)
    assert [c[0] for c in blips] == sorted((c[0] for c in blips), key=sfx.COUNT_PITCHES.index)  # never drops in pitch
    assert all(b[1] - a[1] >= 1 / sfx.MAX_RATE - 1e-6 for a, b in zip(blips, blips[1:]))
    assert len([c for c in sfx.train("countup", 0.0, 0.5, 24, "x") if c[0].startswith("count")]) <= 6  # <= 12/s


def test_typing_gets_a_key_per_two_characters_with_jitter_that_repeats():
    keys = sfx.train("typing", 1.0, 3.0, 40, "a:prompt:1.00")
    assert len(keys) == 20 and all(1.0 <= t <= 3.0 for _, t, _ in keys)
    gaps = {round(b[1] - a[1], 3) for a, b in zip(keys, keys[1:])}
    assert len(gaps) > 1  # not a machine-gun
    assert keys == sfx.train("typing", 1.0, 3.0, 40, "a:prompt:1.00")  # same seed, same cues
    assert len(sfx.train("typing", 0.0, 1.0, 200, "x")) <= sfx.MAX_RATE  # a fast typer stays under 12/s


def test_a_clock_scene_ticks_and_tocks_for_the_whole_scene():
    source, resolved = film("nightfeed", 10.0)
    ticks = sorted(at(c, resolved) for c in sfx.cues_for(source, resolved) if c[0] in ("tick", "tock"))
    assert ticks[0] <= 1.0 and ticks[-1] >= 10.0 - 1.0  # the 0.0 tick lands on the scene whoosh, so it is skipped
    assert all(abs(b - a - 0.8) < 0.02 for a, b in zip(ticks, ticks[1:]))
    assert not hasattr(sfx, "CLOCK_TYPES")


def test_motion_cues_are_anchored_to_the_caption_before_them():
    source, resolved = film("counter", 10.0, value=120)
    cues = sfx.cues_for(source, resolved)
    blips = [c for c in cues if c[0].startswith("count")]
    assert blips and all(c[1].startswith("a.c") for c in blips)
    assert sfx.anchor_at(resolved["scenes"][0], 0.1) == "a+0.1"   # before the first caption: the scene start
    assert sfx.anchor_at(resolved["scenes"][0], 4.0) == "a.c1+0.5"


def test_the_mix_never_plays_more_than_three_cues_at_once_and_the_quietest_drops():
    _, resolved = film("title", 10.0)
    dense = [["key", f"a+{i * 0.05:g}", 0.45, True] for i in range(40)] + [["stamp", "a+1", 0.5, False]]
    out = sfx.mix(dense, resolved)
    assert most_at_once(out, resolved) <= sfx.MAX_OVERLAP
    assert ["stamp", "a+1", 0.5] in out  # the louder beat cue survives the key train
    assert len([c for c in out if c[0] == "key"]) >= 10  # a dense train thins, it doesn't vanish
    ticks = sfx.mix([["stamp", "a+1", 0.5, False], ["tick", "a+1.1", 0.35, True], ["hum", "a+3", 0.9, True]], resolved)
    assert ["tick", "a+1.1", 0.175] in ticks and ["hum", "a+3", sfx.CONTINUOUS_MAX] in ticks  # ducked, capped


def test_a_real_counter_episode_keeps_the_cap_and_gives_every_motion_a_sound():
    source, resolved = film("counter", 10.0, value=120, clock="2:00", meter="ENERGY")
    cues = sfx.cues_for(source, resolved)
    assert most_at_once(cues, resolved) <= sfx.MAX_OVERLAP
    timed = {**resolved, "sfx": [[c[0], at(c, resolved), c[2]] for c in cues]}
    assert build.silent_motions(timed) == []
    assert any(w.startswith("sfx: a countup has no sound") for w in build.silent_motions({**resolved, "sfx": []}))


def test_every_motion_sound_exists_is_listed_and_lasts_as_long_as_the_build_says():
    for name in make_sfx.sounds():
        assert name in build.SFX_DURATION and name in sfx.VOL, name
        with wave.open(str(make_sfx.OUT / f"{name}.wav")) as w:
            assert (w.getframerate(), w.getnchannels()) == (make_sfx.SR, 2), name
            assert abs(w.getnframes() / w.getframerate() - build.SFX_DURATION[name]) < 0.01, name
    assert all(name in build.SFX_DURATION for name, _, _ in sfx.PERIODIC.values())


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
