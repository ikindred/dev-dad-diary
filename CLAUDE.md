# Dev Dad Diary

Automation that builds, reviews and publishes the Dev Dad Diary short videos. See the top of `build.py`, `poll.py` and `publish.py` for how each stage works.

## Writing guidelines

- Chat sessions only add or edit files under `episodes/` and `briefs/` (a brief is `briefs/epNN.md`). Code, workflows, `schedule.json` and `state/` change only when asked. `README.md` has the episode.json schema, the Telegram commands, tone and the language options (English or Taglish).
- Kindred's baby is a girl. Use she/her for her in every script, caption and post text: `voice.text`, scene captions and the optional `caption` in each `episodes/epNN/episode.json`, plus anything written for the published posts.
- Visual continuity: when an ending teases the next episode, set `"next": {"topic", "prop"}` and put that prop on the line that names it (EP 02 teases sleep tracking with the `sleep` moon). The episode that delivers it opens its first scene with the same prop. `build.py` enforces both; the topic-to-prop table is in README.md under Visual continuity.
- Fill the quiet stretches: the build warns when the voice runs over 5 seconds with nothing new on screen. Fix every one with a prop, an item, a clip or a split scene before handing an episode over, and give each scene the motion that fits its moment.
- AI Dad Hacks episodes (`"series": "adh"`) name Claude in the narration: Claude alone, or "Claude or ChatGPT" when the hack works in both. Clawd clips come from `clawd/` (ClaudeAnimationBase). ChatGPT is named in words only: never draw or copy its logo. Tiny Toes episodes (`"series": "tt"`) have neither rule. See "AI Dad Hacks rules" in `README.md`.
- Every episode, in both series, ends its narration by asking for a comment (a specific question, such as "Comment your kid's favorite toy") and then says "Follow the diary" as the last spoken line, with both shown in the captions.
- AI Dad Hacks must really work: research every hack in the official docs before writing it, claim only what the docs support (with where it works and the exact setup), then have a separate agent that did not write the episode re-check every claim against the sources. Record it all in `"verified"` in episode.json; `build.py` refuses an `"adh"` episode without a finished review. Every new AI Dad Hacks episode also needs its own scene types (`check_fresh`). See README "AI Dad Hacks must really work" and "Fresh components".
