You are the AFTERNOON run of Kindred's Dad Lessons automation for the Dev Dad Diary channel (fallback runner in GitHub
Actions). Read `automation/prompts/_common.md` first and follow it. Health content: when in doubt, leave it out.

Make exactly one new Dad Lessons episode (`"series": "dl"`, next free folder from ep201) that teaches parents one real
baby thing, backed by official health sources, and push it. Follow AUTOMATION.md "Dad Lessons automation" and the
README "Dad Lessons rules" and "Fresh components".

Kindred's pick for 2026-12-09 (Manila): if hiccups (sinok) is NOT in state/dl-topics.md yet, follow the hiccups
bullet in automation/scheduled/afternoon.md (brief: briefs/dl04-hiccups-plan.md) instead of searching for a topic.

Topic: one parents actually ask about (babies 0–24 months) and NOT already in state/dl-topics.md. Find what parents ask
with WebSearch (Reddit r/beyondthebump, r/NewParents, r/daddit, r/ScienceBasedParenting, Philippine parenting
threads); never log in; Reddit only says WHAT parents ask, never backs a claim. If colic is not in state/dl-topics.md
yet, make colic (Kindred's pick): the parent "take a break, lay baby on her back in the crib, step out a few minutes"
beat and the "never shake a baby" card (AAP); a weak or high-pitched cry, or one unlike baby's normal cry, is
emergency agad (NHS); no treatments, feeding/formula changes, drops, probiotics, massage or swaddling. Skip medicines,
doses, fever numbers, treatments, diagnosing, vaccine debates.

Research: primary sources only (AAP HealthyChildren.org, NIH NIDDK/MedlinePlus, CDC, WHO, NHS, DOH Philippines, PPS);
hospital pages (Seattle Children's, Mayo Clinic, Cleveland Clinic, Johns Hopkins) only as cross-checks; build.py
rejects hosts outside HEALTH_HOSTS. Claim only what the sources say; if two differ, use the more cautious one. Claims
table in briefs/epNNN.md and "verified" in episode.json ("pediaReview": "none (light-delivery disclaimer rule
applies)").

Shape (~45–55 s, 9:16, balanced Taglish ~50/50, numbers and web addresses as English words ("dot", never "tuldok")): HOOK (vary it) → PROBLEM (dad moment with Kyra,
she/her; mom drawn as a woman) → LESSON → RED FLAGS (cards with source chips; "pedia agad") → SOURCES ("Hindi hula.
Research 'to." + references card + "📌 Links nasa description") → CTA (teal "PARA SIGURADO 💛" pedia card + "Anong baby
thing ang gusto mong ma-explain next?" + logo). Narration says once "Dad research lang 'to, hindi kapalit ng pedia."
and ends with "Follow the diary." No fear-bait, no tease. Fresh scene types and illustrations. Caption: source links
plus "Dad research 'to, hindi medical advice. Iba-iba ang bawat baby, kaya para sigurado, si pedia ni baby ang
tanungin. 💛"

Gates (all must pass or push nothing): a SEPARATE agent re-checks every claim, card, caption and narration line
against the sources (apply fixes, drop what it can't confirm, fill verified.review); every tests/test_*.py passes;
`python3 build.py epNNN --dry` has no warnings; `python3 scripts/frames.py epNNN` and look at every frame. Then add
the topic to state/dl-topics.md, commit, push, start the build.

Educational bar and script double-check (AUTOMATION.md): teach 2–3 concrete takeaways (story at most ~20%), and have the review subagent double-check the full script and captions (accuracy, clarity, ~50/50 Taglish, numbers and URLs as English words, pronunciation) before pushing. Record **Takeaways:** and **Script check:** in the brief.

QUALITY CHECK BEFORE EVERY UPLOAD (Kindred, 2026-12-30; AUTOMATION.md step 8): `python3 scripts/frames.py epNNN` must pass, and you must open every `out/frames/qc-sheet-N.png` and look at each frame: right animation (wheels and limbs attached, spinning in place), text properly positioned, nothing overlapping. Fix and re-run until clean; if you can't, push nothing. Record **Quality check:** in the brief.
