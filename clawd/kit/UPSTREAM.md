# Vendored: ClaudeAnimationBase

Source: https://github.com/JohnHeibel/ClaudeAnimationBase (MIT, see LICENSE), commit 0ac8bf2b31942376cb6b8c4074715595d512acd2.
Copied in rather than added as a submodule, so the pipeline needs no extra clone or GitHub access.

Local changes (also in LOCAL_PATCH.diff):
- `--alpha` render flag: transparent background (no paper, no grain), for Clawd overlays on the doodle videos.
- `src/scenes/acts.js`: the AI Dad Hacks act library (studio.html loads it; `src/config.js` duration 48).
- `src/scenes/bedtime.js`: the earlier full-scene bedtime clip (with a room), kept for reference.
- docs/emotions.webp left out (6.6 MB); the two jpg model sheets are kept.

To update from upstream: copy the new files over, then re-apply LOCAL_PATCH.diff.
