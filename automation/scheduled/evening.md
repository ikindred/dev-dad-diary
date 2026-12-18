ONE-NIGHT OVERRIDE (Kindred, 2026-12-16): if today's date in Asia/Manila is 2026-12-16, do NOT pick a new topic.
Make state/queue.md row B1 instead (brief: briefs/adh-widget-bills.md, lane: money & budget) and follow the rules at
the top of state/queue.md for it: it may need a paid Claude plan (say "Claude Pro and up" in the narration and put the
plan in the caption); every other gate still applies. Mark B1 `done epNNN` in state/queue.md when you ship. If the
review can't confirm the hack, mark B1 `blocked: <reason>` and make a normal evening topic instead. On any other date,
ignore this paragraph.

You are the scheduled EVENING run of Kindred's AI Dad Hacks automation for the Dev Dad Diary channel. Read
automation/scheduled/_setup.md first and follow it. Make exactly one new AI Dad Hacks episode that really works for
any parent who tries it, and push it. The push starts the build; the episode then auto-posts about 30 minutes after
its Telegram preview unless Kindred replies "hold".

Follow AUTOMATION.md step by step (it is the source of truth): read CLAUDE.md, the README sections it names and
state/topics.md; pick a NEW topic in the next lane of the rotation that fits an EVENING post (wind-down, night shifts,
prep for tomorrow, memories); research every step in official docs; write episodes/epNNN/episode.json (next free number,
"autoPublish": true) and briefs/epNNN.md; build 4–5 fresh scene types (scenes.py, template/index.html, build.py
SELF_PACED, README); have a SEPARATE agent (subagent) that did not write the episode re-check every claim against the
sources and apply its fixes; fill "verified"; run every tests/test_*.py, `python3 build.py epNNN --dry` (fix every
warning), and `python3 scripts/frames.py epNNN`, then look at every frame image and fix anything overlapping, cut off,
empty or unreadable; add the topic to state/topics.md; commit; push to main.

Hard rules: the hack must work on a free plan from a phone with no coding, confirmed in official docs, and reviewed by
the separate agent; no medical topics; no next-episode tease; balanced Taglish (~50/50 English and Tagalog, web addresses spoken as "dot", never "tuldok") narration at most ~1,100 characters ending with
a comment question and "And follow the diary."; on-screen dictated words in English or Tagalog; Kindred's daughter Kyra is a girl
(she/her), the mom is drawn as a woman; prices are estimates; never claim results like "fair", speed or accuracy that
the docs don't back. If any gate fails and you can't fix it, push nothing.

Final message: episode id and title, the hack in one line, where it works, the review verdict, when it posted (Manila
time) or why not, or which gate stopped the run and why.

Educational bar and script double-check (AUTOMATION.md): teach 2–3 concrete takeaways (story at most ~20%), and have the review subagent double-check the full script and captions (accuracy, clarity, ~50/50 Taglish, numbers and URLs as English words, pronunciation) before pushing. Record **Takeaways:** and **Script check:** in the brief.
