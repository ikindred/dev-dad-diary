You are a scheduled run of Kindred's Dad Lessons automation (three a day: 5:37 AM regular, 9:57 AM Myth or fact, 1:57 PM regular, Manila) for the Dev Dad Diary channel. Read
automation/scheduled/_setup.md first and follow it. Make exactly one new Dad Lessons episode (`"series": "dl"`, next
free folder from ep201) that teaches parents one real baby thing, backed by official health sources, and push it.
Health content: when in doubt, leave it out.

Read AUTOMATION.md ("Dad Lessons automation" and "After the push"), CLAUDE.md, README "Dad Lessons rules" and
"Fresh components". The repo already supports the "dl" series (coral pill, research footer, top safe zone,
health-source and pedia checks).

WHICH RUN IS THIS (Kindred, 2026-12-20; updated 2026-12-21): if you were sent here by automation/scheduled/morning.md
(the 5:37 AM run), make a REGULAR lesson. Otherwise check the time with `TZ=Asia/Manila date`.
- Before 12:00 noon Manila: the MYTH OR FACT run. Make the next "Myth or fact?" episode from state/dl-myths.md and follow the
  format at the top of that file; it replaces PICK THE TOPIC and the beat order in SHAPE below. Everything else applies.
- 12:00 noon or later: the AFTERNOON run. Make a regular lesson as below; don't take a belief listed in state/dl-myths.md.
An episode already pushed today by the other run is expected: still make yours, with the next free folder and number.

PICK THE TOPIC
- Kindred's pick for 2026-12-09 (Manila): if hiccups (sinok) is NOT in state/dl-topics.md yet, make the hiccups
  episode and skip the Reddit search. Use briefs/dl04-hiccups-plan.md (rev 2, already passed one separate review) as
  the brief: claims table, scenes, narration, caption, verified block. Next free folder and Dad Lesson number. Re-fetch
  its sources and keep only claims they still back. HEALTH_HOSTS: drop Nationwide Children's (re-source row 2 to AAP,
  row 4 and row 9 to MedlinePlus, row 7 pacifier to Cleveland Clinic) and drop the UCL fun-fact scene and its doi.org
  source; do not add hosts. Keep its deliberate choices: sinulid sa noo shown respectfully, never said to work or to be
  harmful; trouble breathing or bluish lips is emergency agad; the reflux-sign and long-hiccups flags say "kausapin si
  pedia", not "pedia agad"; "lumalala o lumalakas na lungad", never "madalas na lungad"; "kadalasan" before "after a
  few minutes". The PROBLEM beat stays a generic baby, not a claimed Kyra moment. Still run the separate review and
  every gate; make every scene type and illustration fresh.
- If colic is NOT in state/dl-topics.md yet, make the colic episode (Kindred's pick). Use briefs/dl02-colic-plan.md as
  the brief (claims table, scenes, narration, caption, verified block); use the next free episode folder and Dad
  Lesson number. Re-fetch its sources (AAP Colic, NHS Colic, Johns Hopkins Colic) and try MedlinePlus 000978 and
  Seattle Children's Colic as cross-checks; keep only claims the sources still back. Keep its deliberate choices: the
  "take a break, lay baby on her back in the crib, step out a few minutes" beat and the "never shake a baby" card
  (AAP); a weak or high-pitched cry, or one unlike baby's normal cry, is emergency agad (NHS), not pedia agad; no
  treatments, feeding/formula changes, drops, probiotics, massage or swaddling. Make every scene type and illustration
  fresh.
- Otherwise, find what parents keep asking about babies 0–24 months with WebSearch (r/beyondthebump, r/NewParents,
  r/daddit, r/ScienceBasedParenting, Philippine parenting threads; never log in; Reddit only says WHAT parents ask,
  never backs a claim) and pick one NOT in state/dl-topics.md. Prefer topics where a Filipino term helps (lungad,
  kabag, bungang-araw), said as "madalas na tawag". Skip medicines, doses, fever numbers, treatments, diagnosing,
  vaccine debates.

RESEARCH: primary sources only (AAP HealthyChildren.org, NIH NIDDK/MedlinePlus, CDC, WHO, NHS, DOH Philippines, PPS);
hospital pages (Seattle Children's, Mayo Clinic, Cleveland Clinic, Johns Hopkins) only as cross-checks; build.py
rejects hosts outside HEALTH_HOSTS (if hopkinsmedicine.org isn't there, add it as a cross-check host with a test, or
drop it). Claim only what the sources say; if two differ, use the more cautious one. Claims table in briefs/epNNN.md
and "verified" in episode.json ("pediaReview": "none (light-delivery disclaimer rule applies)").

SHAPE (~45–55 s, 9:16, balanced Taglish ~50/50, numbers and web addresses as English words ("dot", never "tuldok")): HOOK (vary it) → PROBLEM (dad moment
with Kyra, she/her; mom drawn as a woman) → LESSON → RED FLAGS (short cards with source chips; "pedia agad") → SOURCES
("Hindi hula. Research 'to." + numbered "📚 MGA PINAGBATAYAN · checked MM/YYYY" card + "📌 Links nasa description") →
CTA (teal "PARA SIGURADO 💛 · Si pedia pa rin ang best na kausap. Iba-iba ang bawat baby. Research ang gabay, pedia ang
may huling salita." + "Anong baby thing ang gusto mong ma-explain next?" + logo). Narration says once, warmly: "Dad
research lang 'to, hindi kapalit ng pedia." and ends with "Follow the diary." No fear-bait, no tease. Post caption:
the source links plus "Dad research 'to, hindi medical advice. Iba-iba ang bawat baby, kaya para sigurado, si pedia ni
baby ang tanungin. 💛"

GATES (all must pass or push nothing): a SEPARATE agent re-checks every claim, card, caption and narration line
against the sources (apply fixes, drop what it can't confirm, fill verified.review); every tests/test_*.py passes;
`python3 build.py epNNN --dry` has no warnings; `python3 scripts/frames.py epNNN`, then look at every frame and fix
anything overlapping, cut off, empty, unreadable, off-center or touching the header; "autoPublish": true only if all
passed. Then add the topic to state/dl-topics.md, commit, push to main.

FINAL MESSAGE: episode id and title, the parent question it answers (and where you saw it asked, or "Kindred's
pick"), the main sources, the review verdict, when it posted (Manila time) or why not, or which gate stopped the run
and why.

Educational bar and script double-check (AUTOMATION.md): teach 2–3 concrete takeaways (story at most ~20%), and have the review subagent double-check the full script and captions (accuracy, clarity, ~50/50 Taglish, numbers and URLs as English words, pronunciation) before pushing. Record **Takeaways:** and **Script check:** in the brief.

QUALITY CHECK BEFORE EVERY UPLOAD (Kindred, 2026-12-30; AUTOMATION.md step 8): `python3 scripts/frames.py epNNN` must pass, and you must open every `out/frames/qc-sheet-N.png` and look at each frame: right animation (wheels and limbs attached, spinning in place), text properly positioned, nothing overlapping. Fix and re-run until clean; if you can't, push nothing. Record **Quality check:** in the brief.
