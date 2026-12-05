# Clawd (AI Dad Hacks only)

Clawd is the hand-painted Claude Code character from
[ClaudeAnimationBase](https://github.com/JohnHeibel/ClaudeAnimationBase) (MIT). The kit is copied into `kit/`, with one
local change: an `--alpha` flag that renders Clawd on a transparent background (see `kit/UPSTREAM.md`). Tiny Toes
episodes don't use Clawd.

## The act library: `acts/`

Six 8-second acts, Clawd alone with no background, as transparent webm (VP9 with alpha). Each act opens with its
beat in the first 3 seconds, then keeps moving in an idle, so it can sit under any scene up to 8 seconds.

| File | Act |
| --- | --- |
| `clawd-wave.webm` | hops in and waves hello (hooks, intros) |
| `clawd-droop.webm` | bored → sad → dizzy (the problem, running out of energy) |
| `clawd-think.webm` | thinking → idea → excited hop (asking the AI, the prompt) |
| `clawd-read.webm` | reads a book → starstruck → love (stories, results) |
| `clawd-sleepy.webm` | dozing off with zzz (sleep topics, payoffs at night) |
| `clawd-cheer.webm` | waves goodbye → proud (CTA, endings) |

Use one in any scene as a character clip. `build.py` finds `clawd-*.webm` in `clawd/acts/`, so it doesn't need copying
into the episode:

```json
"clips": [{"file": "clawd-think.webm", "at": 0.2, "place": "char-l"}]
```

Places: `char-l`, `char-c`, `char-r` = a 420px Clawd standing just above the captions, at the left, centre or right.
Pick the side that the scene leaves empty, or place him exactly with `"x"`, `"y"` (top-left corner) and `"w"` (width),
as `episodes/_adh01` does: `{"file": "clawd-read.webm", "at": 0.2, "place": "char-r", "x": 600, "y": 1290, "w": 440}`.

## New acts

Add a function to `ACT` in `kit/src/scenes/acts.js` and its name to `ACTS` (and to the `ACTS` list in
`make_acts.sh`, same order), raise `duration` in `kit/src/config.js` to 8 × the number of acts, then:

```bash
clawd/make_acts.sh            # on a Mac with a GPU
clawd/make_acts.sh --soft-gl  # no GPU: about 0.5 s a frame with 4 workers
```

Read `kit/ANIMATION_GUIDE.md` first: no text in the painting (emotes only), faces change through `emotions()`, and
every beat gets time to read. Check stills before a full render:
`cd clawd/kit && node render.mjs --alpha --stills=1,4,7 --out=out/check`.

## Brand rules

- Clawd is the only AI character on screen. ChatGPT has no official mascot, and we don't draw, copy or animate the
  ChatGPT logo or any other brand mark. ChatGPT is named in words only (narration, captions, a `chat` window title).
- No implied sponsorship: never "partnered with", "sponsored by" or "official".
