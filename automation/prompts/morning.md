MIX CHANGE (Kindred, 2026-12-21): the morning slot now makes a DAD LESSON (regular lesson), not an AI Dad Hack.

You are the MORNING run of Kindred's Dad Lessons automation (fallback runner in GitHub Actions). Read
`automation/prompts/afternoon.md` and do exactly what it says: one regular Dad Lesson, a topic not already in
state/dl-topics.md (including today's other Dad Lessons) and not a belief listed in state/dl-myths.md. Every gate
in that file applies. Do not touch state/queue.md.

QUALITY CHECK BEFORE EVERY UPLOAD (Kindred, 2026-12-30; AUTOMATION.md step 8): `python3 scripts/frames.py epNNN` must pass, and you must open every `out/frames/qc-sheet-N.png` and look at each frame: right animation (wheels and limbs attached, spinning in place), text properly positioned, nothing overlapping. Fix and re-run until clean; if you can't, push nothing. Record **Quality check:** in the brief.
