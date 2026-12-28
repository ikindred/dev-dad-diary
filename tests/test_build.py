"""Self-check for build.py. Run: python3 tests/test_build.py"""
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

EP01 = json.loads((ROOT / "episodes/ep01/episode.json").read_text(encoding="utf-8"))
DURATIONS = {"hook": 4.05, "day": 7.55, "app": 12.2, "cta": 5.49}
CHAR_SECONDS = 0.1  # synthetic takes: every character lasts this long


def rejects(check, ep):
    try:
        check(ep)
    except SystemExit:
        return True
    return False


def derived_ep01():
    """ep01 with its timings stripped, the way a new episode is written."""
    ep = copy.deepcopy(EP01)
    del ep["duration"]
    for scene in ep["scenes"]:
        del scene["start"], scene["voice"]
        scene["captions"] = [text for _a, _b, text in scene["captions"]]
    ep["scenes"][2]["captions"][2] = {"say": "Feeding at two fifty eight.", "show": "Feeding at 2:58 a.m."}
    ep["scenes"][2]["taps"][0]["at"] = "c2+0.05"
    ep["sfx"] = [["whoosh", "hook-0.15", 0.3], ["whoosh", "day-0.15", 0.3], ["tick", "app.c2+0.05", 0.5]]
    ep["voiceTakes"] = "scene"  # these tests pin the per-scene pacing; single takes are tested below
    return ep


def synthetic_takes(ep):
    alignments, durations = {}, {}
    for scene in ep["scenes"]:
        count = len(build.script(scene))
        alignments[scene["id"]] = {
            "characters": list(build.script(scene)),
            "character_start_times_seconds": [i * CHAR_SECONDS for i in range(count)],
            "character_end_times_seconds": [(i + 1) * CHAR_SECONDS for i in range(count)],
        }
        durations[scene["id"]] = round(count * CHAR_SECONDS, 2)
    return durations, alignments


def test_ep01_is_valid_and_unchanged_by_resolution():
    build.check_shape(EP01)
    assert build.resolve_episode(EP01, DURATIONS, {}) == EP01


def test_scene_order_is_free_but_explicit_starts_must_increase_and_missing_field_fails():
    ep = copy.deepcopy(EP01)
    ep["scenes"] = ep["scenes"][::-1]
    build.check_shape(ep)  # any order is a valid shape...
    assert rejects(build.check_timing, ep)  # ...but explicit starts must still increase
    ep = copy.deepcopy(EP01)
    del ep["scenes"][0]["termAt"]
    assert rejects(build.check_shape, ep)


def test_rejects_unknown_sfx_late_caption_and_mixed_timing():
    assert rejects(build.check_shape, {**EP01, "sfx": [["explosion", 1, 0.5]]})
    ep = copy.deepcopy(EP01)
    ep["scenes"][3]["captions"][-1][1] = 99
    assert rejects(build.check_timing, ep)
    ep = copy.deepcopy(EP01)
    del ep["scenes"][1]["start"]
    assert rejects(build.check_shape, ep)


def test_demo_episode_with_all_new_scene_types_passes_shape_and_resolves_anchors():
    demo = json.loads((ROOT / "episodes/_demo/episode.json").read_text(encoding="utf-8"))
    build.check_shape(demo)
    durations, alignments = synthetic_takes(demo)
    resolved = build.resolve_episode(demo, durations, alignments)
    by_id = {s["id"]: s for s in resolved["scenes"]}
    # list items follow captions 1..5 of the scene: beats are seconds from the scene start, strictly increasing
    beats = [item["at"] for item in by_id["list"]["items"]]
    assert beats == sorted(beats) and all(isinstance(b, float) for b in beats)
    caption_starts = [c[0] - by_id["list"]["start"] for c in by_id["list"]["captions"]]
    assert beats == [round(t, 2) for t in caption_starts[1:]]
    assert by_id["compare"]["vsAt"] == by_id["compare"]["right"]["at"]
    assert by_id["time"]["labelAt"] > by_id["time"]["valueAt"]  # "c1+0.8" resolved
    html = build.render_html(resolved, durations)
    for type_ in ("list", "quote", "compare", "stat"):
        assert f'"type": "{type_}"' in html


def test_scene_order_and_count_are_free_but_bad_types_and_late_anchors_fail_before_voice():
    demo = json.loads((ROOT / "episodes/_demo/episode.json").read_text(encoding="utf-8"))
    shuffled = copy.deepcopy(demo)
    shuffled["scenes"].reverse()
    build.check_shape(shuffled)
    assert rejects(build.check_shape, {**demo, "scenes": []})
    assert rejects(build.check_shape, {**demo, "scenes": [{**demo["scenes"][0], "id": f"s{i}"} for i in range(build.scene_types.MAX_SCENES + 1)]})
    bad = copy.deepcopy(demo)
    bad["scenes"][0]["type"] = "carousel"
    assert rejects(build.check_shape, bad)
    late = copy.deepcopy(demo)
    late["scenes"][3]["labelAt"] = "c9"  # the stat scene has 3 captions
    assert rejects(build.check_shape, late)


def test_derived_timings_follow_the_takes():
    source = derived_ep01()
    build.check_shape(source)
    durations, alignments = synthetic_takes(source)
    ep = build.resolve_episode(source, durations, alignments)
    hook, day, app, cta = ep["scenes"]
    # "I just shipped an app." is 22 characters; the next caption starts after the joining space
    assert (hook["start"], hook["voice"]["start"]) == (0, 0.2)
    assert hook["captions"][0] == [0.2, 2.4, "I just shipped an app."]
    assert hook["captions"][1][0] == 2.5
    assert day["start"] == round(0.2 + durations["hook"] + build.SCENE_GAP, 2)
    assert app["captions"][2][2] == "Feeding at 2:58 a.m."  # shown text, timed from the spoken text
    assert app["taps"][0]["at"] == round(app["captions"][2][0] + 0.05 - app["start"], 2)
    assert ep["sfx"] == [["whoosh", 0.0, 0.3], ["whoosh", round(day["start"] - 0.15, 2), 0.3],
                         ["tick", round(app["captions"][2][0] + 0.05, 2), 0.5]]
    assert cta["voice"]["start"] + durations["cta"] + build.TAIL <= ep["duration"] < cta["voice"]["start"] + durations["cta"] + build.TAIL + 0.1
    build.render_html(ep, durations)


def test_derived_rejects_script_that_does_not_match_the_take():
    source = derived_ep01()
    durations, alignments = synthetic_takes(source)
    source["scenes"][0]["captions"][0] = "A different line."
    assert rejects(lambda ep: build.resolve_episode(ep, durations, alignments), source)


def test_rejects_anchor_to_missing_caption():
    ep = copy.deepcopy(EP01)
    ep["scenes"][0]["termAt"] = "c9"
    assert rejects(build.resolve_anchors, ep)


def test_html_has_no_placeholders_and_one_audio_tag_per_cue():
    html = build.render_html(EP01, DURATIONS)
    assert "__" not in re.sub(r"window\.__timelines", "", html)
    assert html.count("<audio ") == 1 + len(EP01["scenes"]) + len(EP01["sfx"])
    assert 'data-duration="32.5" data-width="1080"' in html


def test_caption_cannot_close_the_script_tag():
    ep = copy.deepcopy(EP01)
    ep["scenes"][0]["captions"][0][2] = "</script><script>alert(1)</script>"
    html = build.render_html(ep, DURATIONS)
    assert html.count("</script>") == 2  # gsap include + the composition script


def test_locked_episode_is_refused_and_unlocked_passes():
    assert rejects(lambda ep: build.check_unlocked(ep, "ep01"), {**EP01, "locked": True})
    build.check_unlocked({**EP01, "locked": False}, "ep01")
    build.check_unlocked({k: v for k, v in EP01.items() if k != "locked"}, "ep01")


def test_ep01_is_still_valid():
    # "locked" is deliberately not pinned: ep01 is unlocked for a rebuild, then locked again
    build.check_shape(EP01)


def test_locked_and_posts_never_reach_the_html():
    ep = {**EP01, "locked": True, "posts": {"facebook": {"text": "SECRET-POST-TEXT"}}}
    assert "SECRET-POST-TEXT" not in build.render_html(ep, DURATIONS)


def test_posts_errors_stop_the_build_and_warnings_do_not():
    assert rejects(build.check_shape, {**EP01, "posts": {"instagram": {"text": ""}}})
    build.check_shape({**EP01, "posts": {"tiktok": {"text": "x" * 2300}}})  # a warning, not a failure



def test_thumbnail_defaults_to_the_first_headline_and_keeps_given_fields():
    bare = {k: v for k, v in EP01.items() if k != "thumbnail"}
    assert build.thumbnail_spec(bare) == {"number": 1, "headline": EP01["scenes"][0]["headline"], **build.look(bare)}
    spec = build.thumbnail_spec(EP01)
    assert spec["headline"] == EP01["thumbnail"]["headline"] and len(spec["cards"]) == 2 and spec["note"]


def test_bad_thumbnail_stops_the_build():
    for thumb in ("text", {"headline": ""}, {"color": "red"}, {"cards": [["a", "b"]] * 4}, {"cards": [["only label"]]}):
        assert rejects(build.check_shape, {**EP01, "thumbnail": thumb}), thumb


def test_thumbnail_html_is_filled_and_cannot_close_its_script():
    ep = {**EP01, "thumbnail": {"headline": "x </script><b>", "note": "a & b"}}
    html = build.render_thumbnail_html(ep)
    assert "__THUMBNAIL__" not in html
    assert html.count("</script>") == 1


def test_voice_settings_are_checked_and_mapped():
    build.check_shape({**EP01, "voiceSettings": {"speed": 1.1, "stability": 0.35, "similarity": 0.8, "style": 0.4}})
    for bad in ({}, {"speed": 1.5}, {"tone": 1}, {"style": True}, "fast"):
        assert rejects(build.check_shape, {**EP01, "voiceSettings": bad}), bad
    assert build.api_voice_settings(None) is None
    assert build.api_voice_settings({"similarity": 0.8, "speed": 1.1}) == {"similarity_boost": 0.8, "speed": 1.1, "use_speaker_boost": True}


def test_voice_settings_change_the_take_digest_and_old_takes_stay_valid():
    scene = EP01["scenes"][0]
    import hashlib
    assert build.take_digest(scene, None) == hashlib.sha256(build.script(scene).encode()).hexdigest()
    assert build.take_digest(scene, {"speed": 1.1}) != build.take_digest(scene, None)
    assert build.take_digest(scene, {"speed": 1.1}) != build.take_digest(scene, {"speed": 1.15})


def tagged_ep():
    ep = derived_ep01()
    ep["voiceModel"] = "eleven_v3"
    ep["scenes"][0]["captions"][0] = {"say": "[excited] I just shipped an app.", "show": "I just shipped an app."}
    return ep


def test_audio_tags_need_v3_and_a_clean_show_text():
    build.check_shape(tagged_ep())
    v2 = {**tagged_ep(), "voiceModel": "eleven_multilingual_v2"}
    assert rejects(build.check_shape, v2)
    plain = tagged_ep(); plain["scenes"][0]["captions"][0] = "[excited] I just shipped an app."
    assert rejects(build.check_shape, plain)
    only = tagged_ep(); only["scenes"][0]["captions"][0] = {"say": "[excited]", "show": "x"}
    assert rejects(build.check_shape, only)
    assert rejects(build.check_shape, {**tagged_ep(), "voiceModel": "eleven_v9"})


def test_v3_takes_only_a_stability_preset():
    build.check_shape({**tagged_ep(), "voiceSettings": {"stability": 0.5}})
    for bad in ({"stability": 0.35}, {"speed": 1.1}, {"style": 0.4}):
        assert rejects(build.check_shape, {**tagged_ep(), "voiceSettings": bad}), bad


def test_timings_work_whether_or_not_the_alignment_includes_tags():
    for keep_tags in (True, False):
        ep = tagged_ep()
        alignments, durations = {}, {}
        for scene in ep["scenes"]:
            text = build.script(scene) if keep_tags else build.untagged(build.script(scene))
            alignments[scene["id"]] = {"characters": list(text),
                                       "character_start_times_seconds": [i * CHAR_SECONDS for i in range(len(text))],
                                       "character_end_times_seconds": [(i + 1) * CHAR_SECONDS for i in range(len(text))]}
            durations[scene["id"]] = len(text) * CHAR_SECONDS
        out = build.derive_timings(ep, durations, alignments)
        assert out["scenes"][0]["captions"][0][2] == "I just shipped an app."
        a, b, _ = out["scenes"][0]["captions"][1]
        assert a < b


def test_v4_takes_stability_and_similarity_and_natural_language_tags():
    ep = {**tagged_ep(), "voiceModel": "eleven_v4", "voiceSettings": {"stability": 0.36, "similarity": 0.84}}
    ep["scenes"][0]["captions"][0] = {"say": "[Quick, light, playful pace] I just shipped an app.", "show": "I just shipped an app."}
    build.check_shape(ep)
    assert build.untagged(ep["scenes"][0]["captions"][0]["say"]) == "I just shipped an app."
    assert rejects(build.check_shape, {**ep, "voiceSettings": {"speed": 1.1}})


def test_leftover_tira_is_sent_as_ipa_and_timed_as_the_script():
    said = "[curious] Ang daming tira, ubos-tira menu. Tira? Nakatira, natitira."
    sent = build.pronounced(said, "eleven_v4")
    assert sent == "[curious] Ang daming /tiˈɾa/, /uˈbos tiˈɾa/ menu. /tiˈɾa/? Nakatira, natitira."
    assert build.pronounced(sent, "eleven_v4") == sent
    assert build.pronounced(said, "eleven_multilingual_v2") == said  # reads no IPA
    for base in (said, build.untagged(said)):
        timed = build.pronounced(base, "eleven_v4")
        n = len(timed)
        out = build.script_alignment({"characters": list(timed), "character_start_times_seconds": [float(i) for i in range(n)],
                                      "character_end_times_seconds": [float(i + 1) for i in range(n)]}, said, "eleven_v4", b"")
        starts, ends = out["character_start_times_seconds"], out["character_end_times_seconds"]
        assert "".join(out["characters"]) == base and len(starts) == len(ends) == len(base)
        assert starts == sorted(starts) and ends[-1] == n
        assert starts[base.index("menu")] == timed.index("menu")
    real, build.force_align = build.force_align, lambda _path, text: text
    try:  # any other timing shape falls back to aligning the audio with the plain script
        odd = {"characters": ["x"], "character_start_times_seconds": [0], "character_end_times_seconds": [1]}
        assert build.script_alignment(odd, said, "eleven_v4", b"") == build.untagged_text(said)
    finally:
        build.force_align = real


def test_gabi_is_sent_as_night_and_other_words_are_left_alone():
    assert build.pronounced("Araw, gabi, o pareho. Gabi na! Kagabi, gabi-gabi.", "eleven_v4") == \
        "Araw, /ɡaˈbe/, o pareho. /ɡaˈbe/ na! Kagabi, gabi-gabi."
    assert not any("ɐ" in ipa for ipa in build.PRONOUNCE.values())  # the voice read it as "er": "girbi"


def test_model_changes_the_digest():
    scene = EP01["scenes"][0]
    assert build.take_digest(scene, None, "eleven_v3") != build.take_digest(scene, None)


def test_channel_defaults_apply_to_derived_episodes_only():
    defaults = build.voice_defaults()
    assert build.voice_config(derived_ep01())["model"] == defaults["model"]
    assert build.voice_config(EP01) == {**build.LEGACY_VOICE, "file": None}
    assert build.single_take({**derived_ep01(), "voiceTakes": "single"}) and not build.single_take(EP01)
    assert rejects(build.check_shape, {**derived_ep01(), "voiceTakes": "both"})
    assert rejects(build.check_shape, {**derived_ep01(), "voiceFile": "../etc/passwd"})
    assert rejects(build.check_shape, {**EP01, "voiceFile": "take.mp3"})


def test_single_take_is_cut_per_scene_and_timed(tmp=None):
    import shutil
    import tempfile
    if not shutil.which("ffmpeg"):  # the poll job has no ffmpeg; the build job installs it and runs this
        print("skip (no ffmpeg)")
        return
    ep = {**derived_ep01(), "voiceTakes": "single"}
    ep["scenes"][1]["captions"][0] = {"say": "[sighs] Day job, nine to six.", "show": "Day job, nine to six."}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        durations, alignments = build.ensure_voice(ep, d, True, voice_dir=d / "voice", synth=build.silent_take)
        assert set(durations) == {"hook", "day", "app", "cta"}
        assert abs(sum(durations.values()) - build.duration_of(d / "voice/take.mp3")) < 0.3
        assert alignments["day"]["characters"][:3] == list("Day")  # the tag is not spoken, so not timed
        resolved = build.resolve_episode(ep, durations, alignments)
        assert resolved["scenes"][1]["captions"][0][2] == "Day job, nine to six."
        assert resolved["scenes"][1]["start"] == round(resolved["scenes"][0]["voice"]["start"] + durations["hook"], 2)
        again = build.ensure_voice(ep, d, True, voice_dir=d / "voice", synth=lambda *a: (_ for _ in ()).throw(AssertionError("re-voiced")))
        assert again[0] == durations


def test_warnings_for_tags_and_length():
    ep = derived_ep01()
    assert build.episode_warnings(ep, {"duration": 30}) == []
    caps = ep["scenes"][0]["captions"]
    caps[0] = {"say": "[excited, quick pace] I just shipped an app.", "show": "I just shipped an app."}
    caps[1] = {"say": "[laughs] Not for a client.", "show": "Not for a client."}
    text = " | ".join(build.episode_warnings(ep, {"duration": 75}))
    assert "one per scene" in text and "stacks" in text and "75s" not in text  # a long film under 3 minutes is fine
    assert "190s" in " | ".join(build.episode_warnings(ep, {"duration": 190}))


def test_layout_guards():
    app = copy.deepcopy(EP01["scenes"][2])
    app["taps"] = app["taps"] * 2
    assert any("taps" in e for e in build.scene_types.validate(app))
    cta = {**EP01["scenes"][3], "headline": "Next: _sleep tracking_"}
    assert any("headline" in e for e in build.scene_types.validate(cta))
    assert build.scene_types.validate(EP01["scenes"][3]) == []


def test_clips_are_placed_in_film_time_and_cut_to_the_file():
    ep = build.resolve_anchors(copy.deepcopy(EP01))
    ep["scenes"][1]["clips"] = [{"file": "a.mp4", "at": 1.0}, {"file": "b.webm", "at": 0.5, "endAt": 2.0, "place": "full", "from": 1}]
    ep["scenes"][2]["clips"] = [{"file": "a.mp4"}]
    lengths = {"a.mp4": 3.0, "b.webm": 10.0}
    placed = build.place_clips(ep, ROOT, length_of=lengths.get)["clips"]
    day, app = ep["scenes"][1]["start"], ep["scenes"][2]["start"]
    assert placed[0] == {"file": "a.mp4", "start": round(day + 1, 2), "duration": 3.0, "from": 0, "place": "card"}
    assert placed[1] == {"file": "b.webm", "start": round(day + 0.5, 2), "duration": 1.5, "from": 1, "place": "full"}
    assert placed[2]["start"] == app and placed[2]["duration"] == 3.0
    html = build.render_html({**ep, "clips": placed}, DURATIONS)
    assert html.count("<video ") == 3 and 'class="clip vclip full"' in html and 'data-media-start="1"' in html
    ep["scenes"][1]["clips"] = [{"file": "a.mp4", "at": 1.0, "from": 2.9}]
    assert rejects(lambda e: build.place_clips(e, ROOT, length_of=lengths.get), ep)


def test_missing_clip_file_stops_the_build_before_voice():
    ep = copy.deepcopy(EP01)
    ep["scenes"][0]["clips"] = [{"file": "nope.mp4"}]
    assert rejects(lambda e: build.check_clip_files(e, ROOT / "episodes/ep01"), ep)
    assert not rejects(lambda e: build.check_clip_files(e, ROOT / "episodes/ep01"), EP01)


def test_looks_fit_the_type_never_repeat_and_shift_per_episode():
    ep = derived_ep01()
    looks = build.assign_looks(ep)["scenes"]
    for key in ("motion", "transition", "bg"):
        names = [s[key] for s in looks]
        assert len(set(names)) == len(names), (key, names)
    assert looks[0]["motion"] in build.MOTION_FIT["hook"]
    named = copy.deepcopy(ep)
    named["scenes"][0]["motion"] = "blur"
    again = build.assign_looks(named)["scenes"]
    assert again[0]["motion"] == "blur" and "blur" not in [s["motion"] for s in again[1:]]
    other = build.assign_looks({**ep, "number": ep["number"] + 1})["scenes"]
    assert [s["motion"] for s in other] != [s["motion"] for s in looks]
    many = {**ep, "scenes": [{**ep["scenes"][1], "id": f"s{i}"} for i in range(16)]}
    m = [s["motion"] for s in build.assign_looks(many)["scenes"]]
    assert all(a != b for a, b in zip(m, m[1:])) and len(set(m[:8])) == 8


def test_dead_air_is_flagged_with_scene_and_timing():
    resolved = {"duration": 30, "scenes": [
        {"id": "a", "type": "list", "start": 0, "captions": [[0.2, 4, "x"], [4, 12, "y"]], "items": [{"at": 1.0}, {"at": 9.0}]},
        {"id": "b", "type": "list", "start": 13, "captions": [[13.2, 16, "x"], [16, 19, "y"]], "items": [{"at": 1.0}, {"at": 3.0}]}]}
    out = build.dead_air(resolved)
    assert len(out) == 1 and out[0].startswith("scene a: 8.0s")


def test_teaser_prop_must_close_this_episode_and_open_the_next():
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        prev = copy.deepcopy(EP01)
        prev["next"] = {"topic": "sleep tracking", "prop": "sleep"}
        assert rejects(lambda e: build.check_continuity(e, root / "ep01"), prev)  # ending lacks the moon
        prev["scenes"][-1]["props"] = [{"kind": "sleep", "at": "c0"}]
        assert not rejects(lambda e: build.check_continuity(e, root / "ep01"), prev)
        (root / "ep01").mkdir(); (root / "ep01" / "episode.json").write_text(json.dumps(prev))
        nxt = copy.deepcopy(EP01)
        assert rejects(lambda e: build.check_continuity(e, root / "ep02"), nxt)  # opening drops the teased prop
        nxt["scenes"][0]["props"] = [{"kind": "sleep", "at": "c0"}]
        assert not rejects(lambda e: build.check_continuity(e, root / "ep02"), nxt)
        assert rejects(lambda e: build.check_continuity(e, root / "ep01"), {**prev, "next": {"topic": "x", "prop": "rocket"}})




def test_tiny_toes_is_kinetic_and_ai_dad_hacks_is_doodle_and_both_reach_the_html():
    bare = {k: v for k, v in EP01.items() if k not in ("theme", "series", "seriesNumber")}
    assert build.look(bare) == {"theme": "kinetic", "series": "tt", "seriesLabel": "TINY TOES", "seriesColor": "#0b6e75",
                                "seriesNumColor": "#e9a23b", "seriesFooter": "", "seriesNumber": 1}
    adh = build.look({**bare, "series": "adh", "seriesNumber": 3})
    assert adh["seriesLabel"] == "AI DAD HACKS" and adh["seriesNumber"] == 3 and adh["seriesColor"] == "#15191c" and adh["theme"] == "doodle"
    assert build.look({**bare, "theme": "doodle"})["theme"] == "doodle"   # an episode may still override its series look
    html = build.render_html({**EP01, "series": "adh", "seriesNumber": 3}, DURATIONS)
    assert '"seriesLabel": "AI DAD HACKS"' in html and '"seriesNumber": 3' in html


def test_published_episodes_stay_on_the_kinetic_theme():
    for ep_id in ("ep01", "ep02"):
        ep = json.loads((ROOT / "episodes" / ep_id / "episode.json").read_text(encoding="utf-8"))
        assert build.look(ep)["theme"] == "kinetic", ep_id


def test_bad_theme_or_series_stops_the_build():
    for bad in ({"theme": "neon"}, {"series": "vlog"}, {"seriesNumber": 0}, {"seriesNumber": "2"}, {"seriesNumber": True}):
        assert rejects(build.check_shape, {**EP01, **bad}), bad


def test_thumbnail_carries_the_series_pill():
    spec = build.thumbnail_spec({**EP01, "theme": "doodle", "series": "adh", "seriesNumber": 1})
    assert spec["theme"] == "doodle" and spec["seriesLabel"] == "AI DAD HACKS" and spec["seriesNumber"] == 1


def test_ai_dad_hacks_must_name_claude():
    adh = json.loads((ROOT / "episodes/_adh01/episode.json").read_text(encoding="utf-8"))
    assert build.check_look(adh) == []
    quiet = copy.deepcopy(adh)
    for sc in quiet["scenes"]:
        sc["captions"] = [c.replace("Claude", "the AI") if isinstance(c, str) else {k: v.replace("Claude", "the AI") for k, v in c.items()}
                          for c in sc["captions"]]
    assert any("Claude" in e for e in build.check_look(quiet))
    assert build.check_look({**quiet, "series": "tt"}) == []   # Tiny Toes has no such rule


def test_clawd_acts_resolve_from_the_shared_library():
    import tempfile
    saved = build.ACTS_DIR
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        ep_dir = tmp_path / "_x"
        (ep_dir / "clips").mkdir(parents=True)
        acts = tmp_path / "acts"; acts.mkdir(); (acts / "clawd-wave.webm").write_bytes(b"x")
        build.ACTS_DIR = acts
        try:
            assert build.clip_path(ep_dir, "clawd-wave.webm") == acts / "clawd-wave.webm"
            (ep_dir / "clips" / "clawd-wave.webm").write_bytes(b"x")   # an episode's own file wins
            assert build.clip_path(ep_dir, "clawd-wave.webm") == ep_dir / "clips" / "clawd-wave.webm"
            assert build.clip_path(ep_dir, "other.mp4") == ep_dir / "clips" / "other.mp4"
        finally:
            build.ACTS_DIR = saved


def test_hold_keeps_a_scene_up_and_its_last_caption_with_it():
    ep = {"scenes": [{"id": "a", "captions": ["hi"], "hold": 5}, {"id": "b", "captions": ["yo"]}]}
    align = {"characters": list("hi"), "character_start_times_seconds": [0.0, 0.2], "character_end_times_seconds": [0.2, 0.4]}
    out = build.derive_timings(ep, {"a": 1.0, "b": 1.0}, {"a": align, "b": align})
    assert out["scenes"][1]["start"] == 5 and out["scenes"][0]["captions"][0][1] == 5 - build.SCENE_GAP
    assert rejects(build.check_shape, {**EP01, "scenes": [{**EP01["scenes"][0], "hold": 3}] + EP01["scenes"][1:]})   # explicit timing


def test_character_clips_can_be_placed_exactly_and_doodle_paper_is_plain():
    assert build.clip_style({"x": 600, "y": 1290, "w": 440}) == ' style="left:600px;top:1290px;width:440px;height:304px"'
    assert build.clip_style({}) == ""
    adh = json.loads((ROOT / "episodes/_adh01/episode.json").read_text(encoding="utf-8"))
    assert {s["bg"] for s in build.assign_looks(adh)["scenes"]} == {"plain"}


def test_ai_dad_hacks_episodes_never_share_scene_types():
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        def write(name, types, series="adh"):
            (root / name).mkdir()
            (root / name / "episode.json").write_text(json.dumps({"series": series, "scenes": [{"type": x} for x in types]}))
            return json.loads((root / name / "episode.json").read_text())
        write("ep101", ["lockscreen", "call", "outro"])
        write("ep02", ["counter"], series="tt")
        mine = write("ep102", ["title", "counter", "outro"])
        build.check_fresh(mine, root / "ep102")  # outro is shared, a Tiny Toes episode does not count
        clash = write("ep103", ["call", "outro"])
        assert rejects(lambda e: build.check_fresh(e, root / "ep103"), clash)
        build.check_fresh({"series": "tt", "scenes": [{"type": "call"}]}, root / "ep103")  # only AI Dad Hacks


def test_ai_dad_hacks_episodes_must_be_verified_and_reviewed():
    good = {"checked": "2026-12-06", "worksIn": "Claude", "sources": [{"title": "Doc", "url": "https://claude.com/x"}],
            "claims": ["Claude writes a story"], "review": {"by": "subagent", "on": "2026-12-06", "result": "All true"}}
    assert build.check_verified({"series": "adh", "verified": good}) == []
    assert build.check_verified({"series": "tt"}) == []
    assert build.check_verified({"series": "adh"})
    for bad in ({"sources": []}, {"sources": [{"title": "x", "url": "http://x"}]}, {"claims": []},
                {"review": {**good["review"], "result": "pending"}}, {"review": {**good["review"], "by": "me"}}, {"checked": "today"}):
        assert build.check_verified({"series": "adh", "verified": {**good, **bad}}), bad


def test_ai_dad_hacks_captions_are_a_short_story_then_the_prompt():
    good = 'Zero sleep, so Claude planned our meals. Works in Claude or ChatGPT.\n\nPrompt:\n"Plan our meals."\n\n#devdaddiaryph'
    assert build.check_adh_caption({"series": "adh", "caption": good}) == []
    assert build.check_adh_caption({"series": "tt"}) == []
    assert build.check_adh_caption({"series": "adh"})
    assert build.check_adh_caption({"series": "adh", "caption": good.replace("Prompt:", "The prompt:")})
    assert build.check_adh_caption({"series": "adh", "caption": good.replace('"Plan our meals."', "Plan our meals.")})
    assert build.check_adh_caption({"series": "adh", "caption": "x" * 281 + good[good.index("\n\nPrompt:"):]})
    for ep_id in ("ep101", "ep102"):
        ep = json.loads((ROOT / f"episodes/{ep_id}/episode.json").read_text(encoding="utf-8"))
        assert build.check_adh_caption(ep) == [], ep_id


def test_ai_dad_hacks_endings_never_tease_the_next_episode():
    ending = {"id": "cta", "type": "outro", "captions": ["Comment your hack.", "Follow the diary."], "props": [{"kind": "sleep"}]}
    ep = {"series": "adh", "scenes": [ending]}
    build.check_continuity(ep, ROOT / "episodes/ep999")
    assert rejects(lambda e: build.check_continuity(e, ROOT / "episodes/ep999"), {**ep, "next": {"topic": "sleep", "prop": "sleep"}})
    teasing = {**ending, "captions": [{"say": "Next episode, bedtime.", "show": "Next: bedtime"}, "Follow the diary."]}
    assert rejects(lambda e: build.check_continuity(e, ROOT / "episodes/ep999"), {"series": "adh", "scenes": [teasing]})
    build.check_continuity({"series": "tt", "scenes": [teasing]}, ROOT / "episodes/ep999")  # Tiny Toes may tease


# Scoped rules that restyle the same component on purpose (theme overrides under .doodle are skipped too).
SAME_COMPONENT = {".lane .tr", ".lane.zz .tr", ".ptop .tl-tag", ".chatw.tall .chat"}


def test_no_component_borrows_a_hidden_top_level_class():
    # ep101's "3h sleep" labels used .bt-c .sl, and the global .sl starts at opacity 0, so they never showed
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", (ROOT / "template/index.html").read_text(encoding="utf-8"), re.S))
    rules = re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", css, flags=re.S))
    hidden = {s.strip()[1:] for sel, body in rules if re.search(r"opacity:\s*0\s*(;|$)", body)
              for s in sel.split(",") if re.fullmatch(r"\.[\w-]+", s.strip())}
    borrowed = [s.strip() for sel, body in rules if "opacity" not in body for s in sel.split(",")
                if (m := re.search(r"\s\.([\w-]+)$", s.strip())) and m[1] in hidden
                and not s.strip().startswith(".doodle ") and s.strip() not in SAME_COMPONENT]
    assert not borrowed, f"{borrowed} reuse a top-level class that starts hidden; give the component its own class name"



# ---------- ChatGPT-feature episodes (opt-in: aiTool, mascot, extLogo) ----------
TEMPLATE_HTML = (ROOT / "template/index.html").read_text(encoding="utf-8")


def chatgpt_ep():
    return {"series": "adh", "aiTool": "chatgpt", "mascot": "none",
            "extLogo": {"file": "assets/ext/chatgpt-logo.png", "scene": "talk", "motion": "bounce-float"},
            "caption": "Story.\n\nPrompt:\n\"Do it.\"\n\n#devdaddiaryph\n\nNot sponsored. ChatGPT is a trademark of OpenAI.",
            "scenes": [{"id": "cold", "type": "outro", "captions": ["Watch this."]},
                       {"id": "talk", "type": "outro", "captions": ["ChatGPT Skydive."], "clips": [{"file": "cursor.webm"}]}]}


def with_logo_file(check, logo=True):
    """Runs check with build.TEMPLATE pointing at a scratch folder that has (or lacks) the logo file."""
    import tempfile
    saved = build.TEMPLATE
    with tempfile.TemporaryDirectory() as tmp:
        if logo:
            (Path(tmp) / "assets/ext").mkdir(parents=True)
            (Path(tmp) / "assets/ext/chatgpt-logo.png").write_bytes(b"png")
        build.TEMPLATE = Path(tmp)
        try:
            return check()
        finally:
            build.TEMPLATE = saved


def test_chatgpt_feature_episode_passes():
    assert with_logo_file(lambda: build.check_ai_tool(chatgpt_ep(), TEMPLATE_HTML)) == []
    assert build.check_look(chatgpt_ep()) == []                      # names ChatGPT, no Claude needed


def test_without_the_keys_nothing_changes():
    plain = {"series": "adh", "scenes": [{"id": "a", "captions": ["Claude did it."], "clips": [{"file": "clawd-wave.webm"}]}]}
    assert build.check_ai_tool(plain) == []
    assert build.check_look(plain) == []
    no_claude = {"series": "adh", "scenes": [{"id": "a", "captions": ["ChatGPT did it."]}]}
    assert build.check_look(no_claude)                                # default rule still wants Claude


def test_mascot_none_needs_a_chatgpt_feature_episode():
    ep = chatgpt_ep(); del ep["aiTool"]; del ep["extLogo"]
    assert any("mascot override only for ChatGPT-feature episodes" in e for e in build.check_ai_tool(ep))
    ep = chatgpt_ep(); ep["mascot"] = "dog"
    assert with_logo_file(lambda: build.check_ai_tool(ep, TEMPLATE_HTML))


def test_mascot_none_refuses_a_clawd_clip():
    ep = chatgpt_ep(); ep["scenes"][1]["clips"].append({"file": "clawd-cheer.webm", "place": "char-r"})
    errors = with_logo_file(lambda: build.check_ai_tool(ep, TEMPLATE_HTML))
    assert any("no Clawd" in e for e in errors)


def test_ext_logo_rules():
    ep = chatgpt_ep(); ep["extLogo"]["motion"] = "spin"
    assert any("extLogo.motion" in e for e in with_logo_file(lambda: build.check_ai_tool(ep, TEMPLATE_HTML)))
    ep = chatgpt_ep(); ep["extLogo"]["scene"] = "nope"
    assert any("exactly one scene" in e for e in with_logo_file(lambda: build.check_ai_tool(ep, TEMPLATE_HTML)))
    ep = chatgpt_ep(); ep["scenes"][1]["bg"] = "rings"
    assert any("plain dotted paper" in e for e in with_logo_file(lambda: build.check_ai_tool(ep, TEMPLATE_HTML)))
    ep = chatgpt_ep(); del ep["aiTool"]; del ep["mascot"]
    assert any("extLogo only for ChatGPT-feature episodes" in e for e in build.check_ai_tool(ep))


def test_missing_logo_file_names_where_to_get_it():
    assert build.EXT_LOGO_HINT in with_logo_file(lambda: build.check_ai_tool(chatgpt_ep(), TEMPLATE_HTML), logo=False)


def test_chatgpt_caption_needs_the_trademark_line():
    ep = chatgpt_ep(); ep["caption"] = ep["caption"].replace(build.CHATGPT_TRADEMARK, "")
    assert any("trademark" in e for e in with_logo_file(lambda: build.check_ai_tool(ep, TEMPLATE_HTML)))


def test_chatgpt_narration_must_name_chatgpt():
    ep = chatgpt_ep()
    for s in ep["scenes"]:
        s["captions"] = ["Watch this."]
    assert build.check_look(ep)


def test_logo_lint_fails_on_bending_or_recoloring():
    assert build.lint_ext_logo(TEMPLATE_HTML) == []
    block = TEMPLATE_HTML.index("// xlogo:end")
    for bad in ("tl.to(img, { rotation: 5 });", "tl.to(img, { skewX: 4 });", "tl.to(img, { scaleY: 0.8 });",
                "img.style.filter = 'hue-rotate(90deg)';", "img.style.mixBlendMode = 'multiply';", "tl.to(img, { clipPath: 'inset(0)' });"):
        assert build.lint_ext_logo(TEMPLATE_HTML[:block] + bad + "\n" + TEMPLATE_HTML[block:]), bad
    for bad_css in ("transform: rotate(4deg)", "filter: drop-shadow(0 0 2px red)", "mix-blend-mode: multiply",
                    "mask: url(#m)", "width: 300px", "background: #fff", "height: 200px"):
        html = TEMPLATE_HTML.replace(".xlogo { position: absolute;", ".xlogo { " + bad_css + "; position: absolute;", 1)
        if bad_css == "height: 200px":
            html = TEMPLATE_HTML.replace("height: 84px; width: auto", "height: 200px; width: auto", 1)
        assert build.lint_ext_logo(html), bad_css
    elsewhere = TEMPLATE_HTML.replace("const D = 0.45,", 'document.querySelector(".xlogo"); const D = 0.45,', 1)
    assert build.lint_ext_logo(elsewhere)                             # nothing outside the block may touch it
    for bad in ("tl.to(img, { x: 40 });", "img.style.width = '300px';", "tl.to(img, { transform: 'matrix(1,0.2,0,1,0,0)' });",
                "img.style.outline = '2px solid red';", "img.style.transform = 'scale(1, 0.8)';"):
        assert build.lint_ext_logo(TEMPLATE_HTML[:block] + bad + "\n" + TEMPLATE_HTML[block:]), bad


def test_logo_lint_fails_closed_when_the_size_is_unknown():
    no_height = TEMPLATE_HTML.replace("height: 84px; width: auto", "width: auto", 1)
    assert any("exactly one height" in e for e in build.lint_ext_logo(no_height))
    two = TEMPLATE_HTML.replace(".xlogo { position: absolute;", "#hdr .xlogo { height: 400px; }\n      .xlogo { position: absolute;", 1)
    assert any("exactly one height" in e for e in build.lint_ext_logo(two))
    no_header = TEMPLATE_HTML.replace('<div id="hdr"><svg', '<div id="hdr"><svg data-x="1"', 1)
    assert any("size check needs" in e for e in build.lint_ext_logo(no_header))


def test_mascot_none_survives_null_clips():
    ep = chatgpt_ep(); ep["scenes"][1]["clips"] = None
    with_logo_file(lambda: build.check_ai_tool(ep, TEMPLATE_HTML))   # must not raise


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)


# Dad Lessons ("dl"): researched baby explainers in the doodle look, coral pill, a research/pedia footer on every frame.
DL_VERIFIED = {"checked": "2026-12-07",
               "sources": [{"title": "AAP: Why Babies Spit Up", "url": "https://www.healthychildren.org/English/x.aspx"},
                           {"title": "MedlinePlus: Reflux in infants", "url": "https://medlineplus.gov/refluxininfants.html"}],
               "claims": ["Spit-up is stomach contents flowing back up without force"],
               "review": {"by": "subagent", "on": "2026-12-07", "result": "All claims match the sources"},
               "pediaReview": "none (light-delivery disclaimer rule applies)"}
DL_CAPTION = "Dad research 'to, hindi medical advice. Para sigurado, si pedia ni baby ang tanungin.\n\nSources:\n- https://www.healthychildren.org/x"


def dl_ep():
    scene = {"id": "cta", "type": "outro", "captions": ["Dad research lang 'to, hindi kapalit ng pedia.", "Follow the diary."]}
    return {"series": "dl", "seriesNumber": 1, "verified": copy.deepcopy(DL_VERIFIED), "caption": DL_CAPTION, "scenes": [scene]}


def test_dad_lessons_is_doodle_with_a_coral_pill_and_a_footer():
    bare = {k: v for k, v in EP01.items() if k not in ("theme", "series", "seriesNumber")}
    dl = build.look({**bare, "series": "dl", "seriesNumber": 1})
    assert dl["theme"] == "doodle" and dl["seriesLabel"] == "DAD LESSON" and dl["seriesColor"] == "#e2735a"
    assert dl["seriesNumColor"] == "#15191c" and "pedia" in dl["seriesFooter"]
    assert build.look({**bare, "series": "adh"})["seriesFooter"] == ""   # only Dad Lessons carries the footer
    html = build.render_html({**EP01, "series": "dl", "seriesNumber": 1}, DURATIONS)
    assert '"seriesLabel": "DAD LESSON"' in html and "seriesFooter" in html
    tpl = (ROOT / "template/index.html").read_text(encoding="utf-8")
    assert 'id="foot"' in tpl and "E.seriesFooter" in tpl


def test_dad_lessons_rest_on_health_sources_and_a_finished_review():
    assert build.check_verified(dl_ep()) == []
    assert build.check_verified({"series": "dl"})
    ep = dl_ep(); ep["verified"]["review"]["result"] = "pending"
    assert build.check_verified(ep)
    ep = dl_ep(); ep["verified"]["sources"].append({"title": "Reddit thread", "url": "https://www.reddit.com/r/NewParents/x"})
    assert any("health" in e for e in build.check_verified(ep))
    ep = dl_ep(); ep["verified"]["sources"] = [{"title": "Brand blog", "url": "https://enfamil.com/articles/x"}]
    assert build.check_verified(ep)
    assert build.health_source("https://www.niddk.nih.gov/x") and not build.health_source("https://nih.gov.evil.com/x")


def test_dad_lessons_send_parents_to_their_pedia():
    assert build.check_dl(dl_ep()) == []
    assert build.check_dl({"series": "adh"}) == []
    ep = dl_ep(); ep["scenes"][0]["captions"] = ["Dad research lang 'to.", "Follow the diary."]
    assert build.check_dl(ep)                                          # narration never mentions the pedia
    assert build.check_dl({**dl_ep(), "caption": "Dad research 'to. Tanungin ang pedia."})   # no source links
    assert build.check_dl({**dl_ep(), "caption": None})
    ep = dl_ep(); del ep["verified"]["pediaReview"]
    assert build.check_dl(ep)


def test_dad_lessons_stand_alone_and_get_fresh_components(tmp_path):
    ending = {"id": "cta", "type": "outro", "captions": ["Comment mo.", "Follow the diary."]}
    assert rejects(lambda e: build.check_continuity(e, ROOT / "episodes/ep999"),
                   {"series": "dl", "scenes": [ending], "next": {"topic": "sleep", "prop": "sleep"}})
    (tmp_path / "ep101").mkdir()
    (tmp_path / "ep101" / "episode.json").write_text(json.dumps({"series": "adh", "scenes": [{"type": "call"}]}))
    assert rejects(lambda e: build.check_fresh(e, tmp_path / "ep201"), {"series": "dl", "scenes": [{"type": "call"}]})
    build.check_fresh({"series": "dl", "scenes": [{"type": "outro"}]}, tmp_path / "ep201")


def test_tiny_toes_is_doodle_from_ep03_and_only_warns_on_reused_components(tmp_path, capsys):
    bare = {k: v for k, v in EP01.items() if k not in ("theme", "series", "seriesNumber")}
    assert build.look({**bare, "number": 2})["theme"] == "kinetic"           # EP 01 and EP 02 keep the look they were posted in
    assert build.look({**bare, "number": 3})["theme"] == "doodle"
    assert build.look({**bare, "number": 3, "theme": "kinetic"})["theme"] == "kinetic"
    (tmp_path / "ep02").mkdir()
    (tmp_path / "ep02" / "episode.json").write_text(json.dumps({"series": "tt", "scenes": [{"type": "app"}]}))
    build.check_fresh({"series": "tt", "scenes": [{"type": "app"}]}, tmp_path / "ep03")   # no failure, just a nudge
    assert "fresher" in capsys.readouterr().out

