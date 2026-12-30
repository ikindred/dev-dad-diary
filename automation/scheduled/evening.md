ONE-NIGHT OVERRIDE (Kindred, 2026-12-20): if today's date in Asia/Manila is 2026-12-20, do NOT pick a new topic.
Make state/queue.md row F4 instead (Claude + CarPlay for client work; brief with the full script: briefs/adh-carplay.md, lane:
work-from-home parent) and follow the rules at the top of state/queue.md for it; leave row F3 for the morning run. It needs an
iPhone, a car with CarPlay and Claude Pro and up (approved exceptions to the phone-only and free-plan rules; say so in the narration and caption). Every
other gate still applies. Mark F4 `done epNNN` in state/queue.md when you ship. If the review can't confirm the hack,
mark F4 `blocked: <reason>` and make a normal evening topic instead. On any other date, ignore this paragraph.

HOOK RULE (Kindred, 2026-12-21): this is now the only AI Dad Hack of the day. On Instagram 67% of viewers skipped AI
Dad Hacks in the first seconds (Dad Lessons: 43%). The first spoken line AND the first line of the caption must be a
Taglish question about a real parent problem (like the Dad Lessons do, e.g. "Puyat ka na, may client pa?"), not an
English story opener like "Kyra on one arm...". Show the result on screen within 3 seconds. The other hook-rotation
rules still apply within this.

You are the scheduled EVENING run of Kindred's AI Dad Hacks automation for the Dev Dad Diary channel. Read
automation/scheduled/_setup.md first and follow it. Make exactly one new AI Dad Hacks episode that really works for
any parent who tries it, and push it. The push starts the build; the episode then auto-posts about 30 minutes after
its Telegram preview unless Kindred replies "hold".

Follow AUTOMATION.md step by step (it is the source of truth): read CLAUDE.md, the README sections it names and
state/topics.md; FIRST check state/queue.md: if a row is `queued`, make that topic (Kindred's pick) from its brief and
follow the rules at the top of state/queue.md (a queued topic may need a paid Claude plan or a coding workflow, said in
the caption and narration); otherwise pick a NEW topic in the next lane of the rotation that fits an EVENING post (wind-down, night shifts,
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

QUALITY CHECK BEFORE EVERY UPLOAD (Kindred, 2026-12-30; AUTOMATION.md step 8): `python3 scripts/frames.py epNNN` must pass, and you must open every `out/frames/qc-sheet-N.png` and look at each frame: right animation (wheels and limbs attached, spinning in place), text properly positioned, nothing overlapping. Fix and re-run until clean; if you can't, push nothing. Record **Quality check:** in the brief.
