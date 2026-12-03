# Dev Dad Diary

Automation that builds, reviews and publishes the Dev Dad Diary short videos. See the top of `build.py`, `poll.py` and `publish.py` for how each stage works.

## Writing guidelines

- Chat sessions only add or edit files under `episodes/` and `briefs/` (a brief is `briefs/epNN.md`). Code, workflows, `schedule.json` and `state/` change only when asked. `README.md` has the episode.json schema, the Telegram commands, tone and the language options (English or Taglish).
- Kindred's baby is a girl. Use she/her for her in every script, caption and post text: `voice.text`, scene captions and the optional `caption` in each `episodes/epNN/episode.json`, plus anything written for the published posts.
