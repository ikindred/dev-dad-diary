# Spec: sound effects for every component motion

Status: built on `feat/sfx-every-component` · Owner: Kindred · Repo: ikindred/dev-dad-diary · Drafted 2026-12-15
Branch: `feat/sfx-every-component` (separate from `feat/upload-post`)

## Why
`scripts/sfx_from_beats.py` already gives a sound to every *beat* (keys ending in `At`, list items, stamps, chips),
and it ticks a hardcoded `CLOCK_TYPES` list of 10 scene types. **Continuous motion has no sound**, though:
numbers counting up, progress/budget bars filling, meters draining, typing, timers running, waveforms and mic pulses,
doodles drawing themselves, phones ringing, feeds scrolling, bottles filling, hearts floating up.
There are 191 scene types in `scenes.SCENE_TYPES`, and most of them have at least one of these motions.
*Corrected 2026-12-17:* there are 228 (`len(scenes.SCENE_TYPES)` at 2634c20), 253 after the rebase onto 95aaa17 (ep124, ep125, ep126 and ep213 added 25).

## Goal
Every motion of every component has its own sound, and that is **enforced**, so a new component can't ship silent.

## 1. Motion registry (single source of truth)
Add `MOTIONS` in `scenes.py` (or a new `motions.py`). It maps **every** scene type to the motions it animates:
*Corrected 2026-12-17:* `scenes.MOTIONS` already exists (the entrance motions rise/pop/slide/... used by `build.assign_looks`), so the
registry is `SOUND_MOTIONS` in a new `motions.py`. Each entry is `{"kind", "el", "when"}`, where
`when(scene, length)` returns the motion's window(s) in scene-relative seconds, computed the way the template does.

```python
MOTIONS = {
    "counter":   [{"kind": "countup", "el": "value"}, {"kind": "clock", "el": "clock"}, {"kind": "drain", "el": "meter"}],
    "payoff":    [{"kind": "countup", "el": "value"}],
    "storybook": [{"kind": "draw", "el": "doodle"}],
    "title":     [],            # explicit empty = checked, no continuous motion
    ...
}
```

Kinds and their sound (cue trains are spread across the motion's real duration):

| kind | what moves | sound |
|---|---|---|
| `countup` | a number climbs | `count` blip per step, pitch rising, capped at ~12 blips/s, `ding` on the final value |
| `fill` | progress/budget bar, bottle, track fills | `fill` riser stretched to the fill time, `pop` per colored segment |

*Corrected 2026-12-17:* a cue cannot be stretched: its play length is fixed per name in `build.SFX_DURATION`. `fill` (0.6 s) is used
for fills under 1 s and `fill-long` (1.4 s) for longer ones. Per-segment pops already come from the beat rules.

| `drain` | meter or battery empties | `drain` falling tone |
| `clock` | a wall clock or dial | `tick`/`tock` every 0.8 s (replaces `CLOCK_TYPES`) |
| `timer` | REC timer or digital timer runs | soft `tick` every 1 s |
| `typing` | text typewrites (chat prompt, dictation) | `key` per ~2 characters, randomized ±15% timing |
| `wave` | mic pulse, waveform, voice orb, sound rings | `hum` loop under the motion, low volume |
| `draw` | a self-drawing doodle or line | `scribble` (long) or `scribble-short`, matched to the stroke length |
| `ring` | a phone ringing | `ring` buzz pattern until it's answered |
| `scroll` | a feed or list scrolling | `swish` per flick |
| `drop` | items falling or tumbling into place | `plop` per item |
| `float` | hearts, z's, bubbles floating up | `bubble` per item, quiet |

*Corrected 2026-12-17:* idle loops that only breathe or bob (a mascot bobbing, a glow pulsing) get no sound. A loop gets a sound only
when it is one of the kinds above (rings pulsing, z's floating, drips falling). Periodic kinds repeat at the template's
own loop period when the registry gives one, else at the default above.


**Timings come from the template, not guesses.** Read each component's animation start/duration from
`template/index.html` (CSS/JS timelines). If a motion's timing is driven by episode data (`seconds`, `value`, the
number of segments), compute it the same way the template does. Put the per-type timing helpers next to `MOTIONS`.

## 2. New sound assets
Add `count`, `fill`, `drain`, `hum`, `ring`, `swish`, `plop` and `bubble` to `template/assets/sfx/` and `build.SFX_DURATION`.
Make them **deterministically** with a script (`scripts/make_sfx.py`, numpy + soundfile/ffmpeg: envelopes, sine/noise,
no samples), so they're license-clean and cost no ElevenLabs credits. Match the loudness of the existing wavs
(peak-normalize like `pop.wav`), keep them short and playful to fit the doodle look, and add them to `VOL`.
`countup` pitch steps can come from one `count.wav` played via a rate tag, or from 3–4 pre-pitched files, whichever
the HyperFrames audio tag supports.
*Corrected 2026-12-17:* numpy, scipy and soundfile are not installed and not in `requirements-sfx.txt`, so `make_sfx.py` uses only the
standard library (`math`, `random` with a fixed seed, `wave`), writing 48 kHz stereo 16-bit like `gen_sfx_extra.py`,
peak-normalized to 0.8. HyperFrames 0.10.10 reads `data-playback-rate` on media, but using it needs a 4th cue field and
an audio-render check, so pitch comes from four pre-pitched files: `count`, `count-2`, `count-3`, `count-4`.
Volumes live in `sfx_from_beats.VOL`. `template-src/` is not a mirror of `template/assets/sfx` (it holds only the first
nine sounds), so the new wavs go in `template/assets/sfx/` only.

## 3. `sfx_from_beats.py`
- Keep every existing beat rule (whoosh per scene, stamps, chips, rattle, success).
- Add motion cue trains from `MOTIONS`, anchored to the scene start/caption like today, so they follow a re-recorded voice.
- **Mix guard:** at most 3 cues overlapping at once (drop the quietest), keep continuous trains (`hum`, `fill`)
  ≥ 6 dB under the voice, and duck tick trains while a `stamp`/`success` plays. Music stays at 0.13.
  *Corrected 2026-12-17:* "≥ 6 dB under the voice" is gain, not measured loudness: voice plays at volume 1.0, so `hum` and `fill`
  cues are capped at volume 0.5. Overlap counts each cue's `SFX_DURATION`; the quietest drops first and motion cues lose
  ties to beat cues. A motion cue within 0.06 s of a beat cue is skipped as a duplicate.
- Remove `CLOCK_TYPES`, since the `clock` kind replaces it.

## 4. Enforcement
- `tests/test_scenes.py`: every name in `SCENE_TYPES` has a `MOTIONS` entry. A missing entry fails, so a new
  component author has to decide.
- `build.py` warning, like the quiet-stretch warning: a scene whose type has motions but no sfx cue inside that
  motion's window prints `sfx: <scene> <kind> has no sound (run scripts/sfx_from_beats.py epNN --write)`.
  *Corrected 2026-12-17:* it is skipped for locked episodes, like the existing "only N sound cues" warning, so old published
  episodes don't flood the log. The window is padded by 0.1 s on each side.
- Update `CLAUDE.md` (Sound effects bullet) and `AUTOMATION.md`: "new component → add its `MOTIONS` entry and
  sound kind". Update the README sound section.

## 5. Which episodes change
- New episodes get it automatically: scheduled runs already call `sfx_from_beats.py --write`.
- **Locked/published episodes are not touched** in this PR.
- Prove it on two fresh test renders that aren't locked (use `episodes/_demo` or a copy of one counter-heavy and one
  typing-heavy episode). Run `scripts/frames.py` and listen to the mp4. Report any scene type where the template
  timing was unclear.

## Tests
`tests/test_scenes.py` (registry coverage), plus a new `tests/test_sfx.py` covering: a countup of 0→120 over 2 s
gives ≤ 24 blips + a ding; typing 40 chars gives ~20 keys; a clock scene ticks the whole scene; the overlap cap holds;
cues are anchored to captions. Run all `tests/test_*.py`.

## Open decision (Kindred)
Re-run sfx on the old episodes when they're rebuilt for the YouTube backfill? That means editing locked
`episode.json` files, so the default is **no** unless he says yes.
