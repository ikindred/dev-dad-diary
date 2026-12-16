# Build spec — AI Dad Hack: ChatGPT Skydive (+ ChatGPT-feature overrides)

Repo: `~/Documents/Personal/Projects/dev-dad-diary` · Series: AI Dad Hacks (`"series": "adh"`)
Written 2026-12-16. Two parts: (A) patch `build.py` for one-off ChatGPT-feature episodes, (B) build the episode.

Read first: `README.md` (Fresh components table), `AUTOMATION.md`, `state/topics.md`, and the most recent posted adh episode folder as the reference for episode.json shape, scene files, sfx and captions. Follow existing conventions over anything in this spec that conflicts; note the conflict in the PR description.

---

## A. build.py — ChatGPT-feature overrides (opt-in, per episode)

Default behaviour must not change: every episode without these keys still requires Clawd in every scene and still refuses third-party logos.

### New episode.json keys
```json
"aiTool": "chatgpt",
"mascot": "none",
"extLogo": {
  "file": "assets/ext/chatgpt-logo.png",
  "scene": "talk",
  "motion": "bounce-float"
}
```

### Rules build.py enforces
1. `mascot: "none"` is allowed **only** when `aiTool == "chatgpt"`. Otherwise fail: "mascot override only for ChatGPT-feature episodes".
2. With `mascot: "none"`, skip the Clawd-per-scene check; fail if any scene still references a `clawd/acts/` clip (no mixing).
3. `extLogo` allowed only when `aiTool == "chatgpt"`; exactly one scene; file must exist. If missing, fail with: "Add the official ChatGPT logo from openai.com/brand at assets/ext/chatgpt-logo.png".
4. `extLogo.motion` allowlist: `"none" | "fade" | "bounce-float"`. Anything else fails.
5. The logo is rendered as one untouched image layer:
   - transforms allowed: translateY, opacity, **uniform** scale only.
   - forbidden on that layer: rotate, skew, non-uniform scale (squash/stretch), filters, blend modes, recolor, masks, crop, doodle stroke/rough effect. Add a lint that fails if the logo element gets any of these.
   - rendered height ≤ the Dev Dad Diary header logo height; placed on plain dotted paper (no card art behind it).
6. With `aiTool == "chatgpt"`, the caption must contain `Not sponsored. ChatGPT is a trademark of OpenAI.` Fail if missing.
7. Narration check: with `aiTool == "chatgpt"`, do **not** require the word "Claude" (current rule does); instead require "ChatGPT" at least once.
8. Fresh-components check still applies to all other scenes.

### `bounce-float` motion
- Enter: starts 120 px above final spot, opacity 0→1 over first 80 ms, drops in with 2 decaying bounces, ~500 ms total, uniform scale 0.9→1.0.
- Hold: vertical bob ±6 px, sine, ~1.2 s loop, until scene exit.
- Exit: whatever the scene's normal exit is (fade/slide the whole layer).
- SFX: soft "boing" on first landing (pick from the existing sfx library, or add one; register it per the sfx-every-component convention).

Add tests for each rule (passing ChatGPT episode, failing cases: mascot none without aiTool, rotate on logo, missing caption line, Clawd clip present with mascot none, motion not in allowlist).

Update README (series rules section) with a short "ChatGPT-feature episodes" note mirroring these rules.

---

## B. Episode: ChatGPT Skydive

**Folder / number:** next free `ep1NN` and `#N` from `state/topics.md`. Log the topic there.
**Title:** `AI Dad Hack #N: Hawak ko si Kyra. ChatGPT ang may hawak ng mouse.`
**Lane:** WFH dad / work.
**Hook:** "watch this" cold open. If either of the last two posted adh episodes used "watch this", switch to bold claim and change narration line 1 to: `Hindi ko hinawakan yung mouse. Pero tapos na yung report.`
**Mascot:** none. Guide character is an original doodle **mouse cursor with a parachute** (new illustration, no brand marks). It appears in every scene, with its own motion per scene (glide, swoop, land, wiggle). Never reuse the same motion twice.

### Scenes (fresh components; check the README table and rename on conflict)
```
cold     soloclick    Mac screen doodle: cursor zooming across a spreadsheet by itself · Papa's arms full with sleeping Kyra · parachute cursor glides in
talk     talkwave     Voice waveform pill → official ChatGPT logo bounce-float (extLogo) · "ChatGPT Skydive" text pill wiggles beside it · parachute cursor swoops past · words become actions (bold ✓ sort ✓ red ✓), tick sfx per action
sheet    sheetsnap    Doodle spreadsheet: header bolds, rows shuffle by due date, overdue cells flash red · parachute cursor lands on each change
cal      calslide     Calendar blocks: 3 PM slides to tomorrow, "Pedia 2–4" block drops in
teach    circlehint   Unfamiliar app doodle, hand-drawn circle + arrow on "Export" · "show me where" sticker
safety   holdup       "Send message?" card with 3-second countdown ring · tiny Kyra hand bumps the trackpad → "You're in control" toast · "Esc Esc" keycaps press
catch    usagejar     Jar fills while the mic listens in silence · chips: "Mac only" · "Pro / Business Premium" · "macOS 26+"
cta      outro        "Anong work task ang ipapagawa mo?" · Follow the diary (brand lockup, no Clawd)
```
Rich sfx per the channel rule: a sound for every pill, check, block, keycap and toast. Music at the channel level (0.13). Keep the header logo/series pill and captions inside the top/bottom safe zones. No dead air: every narration line has motion on screen.

### Narration (ElevenLabs eleven_v4, English-leading Taglish, numbers as words)
```
Watch this. Hindi ko hinahawakan yung mouse. Hawak ko si Kyra, tulog.
Pero yung client report ko? Gumagalaw. [whispers] ChatGPT Skydive.
New feature sa ChatGPT Mac app. Sasabihin mo lang, siya ang magki-click.
Control plus Space, then I just talk: open my tracker, bold the header, sort by due date, highlight overdue in red.
[chuckles] Nag-start na siya habang nagsasalita pa ako.
Next: move my three p.m. call to tomorrow, block two to four for the pedia.
May bagong app sa work? Sabihin mo, "show me where to click." Bibilugan niya on screen.
Before it sends a message or deletes files, it pauses muna for you to check.
And if Kyra grabs the trackpad? Ikaw ulit ang in control. Escape twice to stop.
Catch: Mac only, ChatGPT Pro or Business Premium. And listening time counts, kahit tahimik ka.
Setup is in the caption.
Anong work task ang ipapagawa mo habang buhat ang baby? Comment below.
And follow the diary.
```

### Caption
```
ChatGPT Skydive — ChatGPT Pro or Business Premium, Mac only (macOS 26+).
1. Update the ChatGPT Mac app. Allow screen recording + control when macOS asks.
2. Press Control + Space (or the Skydive icon in the Dock). Turn on voice.
3. Say it while holding the baby:
   "Open my client tracker. Bold the header, sort by due date,
    highlight anything overdue in red."
   "Move my 3 PM call to tomorrow and block 2 to 4 for the pedia."
   "I'm new to this app — circle where I click to export a PDF."
4. It pauses before sending messages or deleting files. Move the mouse to take over.
   Esc twice to stop.
Heads-up: listening time counts toward your weekly Skydive usage, even when you're quiet.
Not sponsored. ChatGPT is a trademark of OpenAI.
```

### verified block (episode.json)
- `checked`: build date · `worksIn`: "ChatGPT desktop app for macOS (macOS 26+); ChatGPT Pro outside EEA/UK/Switzerland, or Business Premium"
- `sources`: `https://openai.com/index/meet-skydive/`, `https://learn.chatgpt.com/docs/features/skydive`
- `claims`:
  1. Skydive is in the ChatGPT desktop app for macOS; needs macOS 26+.
  2. Plans: Pro (outside EEA/UK/Switzerland) and Business Premium.
  3. Opens with Control + Space, the Dock icon, or the in-app icon.
  4. Voice or typing; can start before you finish speaking.
  5. Clicks/types/scrolls across apps (spreadsheet and calendar tasks are the docs' suggestions).
  6. Annotates the screen to show where to click.
  7. Pauses for review before sending messages / permanently deleting files.
  8. Moving the mouse takes control back; Esc twice stops.
  9. Listening time counts toward usage even when silent.
- `review`: run a **separate subagent** that did not write this episode. It fetches both sources and marks each claim confirmed / changed / dropped. If a claim fails, fix the narration and caption to match, then re-run the review. build.py must still refuse an unfinished review.

### Guardrails
- No Clawd, no Claude mention, no OpenAI wordmark, no Blossom drawn or redrawn. Only the one official logo file, as is.
- No real client names, numbers or calendar entries; doodle placeholders only.
- Don't show macOS permission dialogs verbatim (a doodle "Allow" card is fine).

### Done when
- Part A tests pass, and existing episodes still build unchanged (run the full build on the last 2 adh episodes as regression).
- The episode renders and the review is complete. Then post a Telegram review message per AUTOMATION.md (no auto-post until Kindred has seen this first ChatGPT-feature episode).
- Branch + PR: `feat/chatgpt-feature-overrides-skydive`.
