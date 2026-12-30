# AI Dad Hacks automation (scheduled runs)

Mix since 2026-12-21: 3 Dad Lessons a day (5:37 AM regular, 9:57 AM Myth or fact, 1:57 PM regular) and 1 AI Dad Hack
(6:43 PM, which also takes `state/queue.md` rows and opens with a Taglish parent-problem question). Each scheduled run
makes one episode and pushes it. GitHub builds it (voice, render),
the Telegram bot sends the preview, and the episode auto-posts to Facebook, Instagram and TikTok 30 minutes later
unless Kindred replies `hold epNN` (one episode) or `pause` (everything, until `resume`). YouTube posts too when
`PUBLISH_ROUTES` routes it to Upload-Post; otherwise it stays manual.
YouTube uploads only run inside `now_windows` in `schedule.json` (4:10-10:30 PM Manila, when Upload-Post's shared quota
is fresh): an episode that goes out earlier is live on the other networks at once and its Short is booked for the next
free slot, at most 7 booked a day.

| Run (Manila) | Posts around | Topic mood |
| --- | --- | --- |
| 5:37 AM | ~7:15 AM | morning: plan the day, mornings, errands, work-from-home |
| 6:43 PM | ~8:30 PM | evening: wind-down, night shift, prep for tomorrow, memories |

Every day, weekends included. A run that can't make an episode that really works pushes nothing and says why.

## Depth bar (every series, every run; Kindred, 2026-12-13)

Kindred held a shallow episode (Claude rewrites a text to the wife) and asked for solid episodes only. Before writing,
the topic must pass all of these, or pick another:
- **Real work, real stakes.** Claude does a multi-step job a parent would actually do again next week (paperwork,
  palengke run, client or dev work, chores, the house), not a one-shot "Claude rewrites / writes a cute thing".
- **A feature worth learning.** The viewer learns a Claude capability they probably don't use yet: voice mode that
  keeps state while you work, web search with sources, files and spreadsheets, Projects, connectors and MCP, skills
  and plugins, Claude Code, smart-home or device setups. Say exactly where it is and on which plan.
- **Checkable payoff.** The result can be verified (sources, a file, a working setup) and the episode shows how.
- Prefer Kindred's own workflows (`state/queue.md`, `briefs/adh-kindred-picks.md`) over invented ones.
Dad Lessons: topics with real confusion or real stakes (what's normal vs a red flag, a decision parents must make),
never trivia. Tiny Toes: real app features shown with real data. Write one line in the brief: **Why it's deep:**.

### Educational bar and script double-check (every series, every episode; Kindred, 2026-12-15)

- **Teach, don't just tell a story.** Every episode leaves the viewer with 2–3 concrete takeaways they can use or
  repeat: the exact steps or prompt, a number or rule with its source, the why behind it, where it is and on which
  plan. The dad moment is the hook, about 20% of the runtime at most; the rest is the lesson. Tiny Toes episodes
  teach the real parenting fact or practice behind the feature (sourced like Dad Lessons), not only the app.
  List the takeaways in the brief as **Takeaways:**.
- **Double-check the script before any build.** A separate pass (in scheduled runs, the review subagent; in chat,
  a second read before pushing) reads the full spoken script and captions and fixes: every claim matches its source;
  each takeaway is stated plainly enough to act on; balanced Taglish ~50/50 that sounds natural; numbers and
  web addresses as English words ("claude dot ai", never "tuldok"); words the voice may mispronounce; she/her for
  Kyra; nothing vague, filler or repeated; comment ask then "Follow the diary". Record it in the brief as
  **Script check:** with what was changed.
- **Tagalog stress (every series; Kindred, 2026-12-25: ep138 said "tira" as "shot", not "leftovers").** For every Tagalog
  word whose meaning changes with stress, check that the voice will say the meaning in this line. `pronounce.json` fixes
  words that always mean one thing here (`tira` = leftovers, ti-RÁ) in every new take; keep writing them normally.
  For a word that goes both ways, put its IPA between slashes in `say` and the normal word in `show`: bukas = tomorrow
  `/ˈbukas/`, open `/buˈkas/`; basa = read `/ˈbasa/`, wet `/baˈsaʔ/`. Unsure of the stress? Reword the line. List the
  words checked under **Script check:**. When Kindred corrects a word, add it to `pronounce.json`.

## Steps for one run (follow in order, stop at any failed gate)

1. **Read the rules first:** `CLAUDE.md`, README sections "AI Dad Hacks must really work", "Fresh components",
   "AI Dad Hacks rules", and `state/topics.md` (every topic already used, with its lane and tools).
2. **Pick a topic.** MORNING runs: if `state/queue.md` has a row with status `queued`, make that topic and follow
   the rules at the top of that file (they replace the free-plan and no-coding rules below for that episode only).
   Otherwise: it must be new (not in `state/topics.md`, not a near-duplicate), in the lane after the last
   one used (rotation below), and fit the run's mood. A real problem of parents of a newborn/baby (Kindred's
   daughter Kyra is one month old in December 2026; adjust as she grows), solved with Claude, Claude plus a
   connector or another app, or another tool. It must work for an ordinary parent on a **free plan**, from a phone,
   with no coding. Never medical topics (fever, dosing, symptoms, rashes, sleep training safety, feeding amounts),
   never money advice beyond simple budgeting, never anything that needs a real person's private data.
   Lanes, in rotation: meals & grocery · sleep & night shifts · money & budget · home logistics · parent
   teamwork · milestones & memories · work-from-home parent · learning on the go.
3. **Research it in official docs** (support.claude.com, claude.com, docs.claude.com, code.claude.com; the other
   tool's own help center; help.openai.com for any ChatGPT claim). Confirm every step a viewer would do: where the
   button is on mobile, which plan, limits, languages (Claude dictation and voice mode
   support Tagalog since 2026-12-17, in beta, so dictated words on screen may be Tagalog or English; the docs don't confirm
   mixed Taglish in one dictation, so don't claim it; the launch episode is queue row F1, so other runs don't make it). Say "Works in Claude or ChatGPT" only if both are confirmed. If a step can't be confirmed, change the
   hack or pick another topic.
4. **Pick a hook style that differs from the last two episodes** (read their first scene and the "Hook" line in
   their briefs). Don't default to "I'm exhausted / here's my problem": ep101–ep103 all opened that way. Rotate:
   result first (show the payoff, then how) · a bold number or claim · a question to the viewer · "watch this" (the
   prompt going in, cold open) · a myth or "you're doing it wrong" · a sweet or funny baby moment · a POV line. A
   tired-parent opener is fine now and then, never twice in a row. Write the style as `**Hook:**` in the brief.
5. **Write the episode** as `episodes/epNNN/episode.json` (next free number from ep103) plus `briefs/epNNN.md`:
   `"series": "adh"`, next `"seriesNumber"`, `"autoPublish": true`, balanced Taglish narration (~50/50 English and Tagalog, numbers and
   web addresses spoken in English words, e.g. "claude dot ai", never "tuldok"; 1–3 natural audio tags), 45–60 s, narration at most ~1,100 characters (ElevenLabs credits). End with a
   specific comment question, then "And follow the diary." No next-episode tease. Caption: one or two short lines,
   then the prompt. Kyra is a girl (she/her); the mom is drawn as a woman (`"look": "woman"` where a type has it).
   Prices are labeled estimates. Food: food-safety words where cooking or leftovers appear.
   **YouTube title:** keep `posts.youtube.title` (or `title`, when there is no youtube block) under 100 characters.
   YouTube rejects longer titles (Upload-Post HTTP 400). `build.py` warns past 100. As a safety net, `publish.py`
   ends a longer title at its last natural break (", so", ". ", "? ", ": ", else ", "), keeping the
   "AI Dad Hack #N:" / "Dad Lesson #N:" prefix whole, and puts the full title as the description's first line.
   **Sound effects (every episode):** after the scenes and beats are final, run
   `python3 scripts/sfx_from_beats.py epNNN --write` (needs the voice takes, so after the first build/voice step). It gives
   every on-screen beat its own sound, every motion in `motions.SOUND_MOTIONS` a cue train (count blips, typing keys,
   fills, clock ticks, mic hums...), a rattle on rattle cards and a `success` at the end. Never ship the bare
   whoosh-and-pop track; re-run it whenever scenes or beats change, and fix every `sfx: <scene> <kind> has no sound`
   warning the same way. A new component needs its `SOUND_MOTIONS` entry and sound kind (README "Sound effects").
6. **Build fresh components.** Every scene type except `outro` must be one no other AI Dad Hacks episode uses
   (`build.py` enforces it): add 4–5 new types to `scenes.py` (SCENE_TYPES, REQUIRED, LIMITS, check, CHECKS), draw
   them in `template/index.html` (CSS + `BUILD.<type>`), add each to `SELF_PACED` in `build.py`, document each in
   README with a valid `{"id": ...}` example and the owners table. Give every scene a Clawd act (`clawd/acts/`),
   chain two acts when a scene runs over ~8 s. Keep content above y≈1180 where Clawd stands (default `char-*` spot), and leave the caption band (y≈1490–1620) and the bottom guard (below y 1660) clear. The main object of a scene snaps up under its headline on its own.
   **Illustrations (every series; Kindred rejected the first ep223 `ductmap`, 2026-12-23):** no cropped or partial heads,
   floating facial features or textbook-style anatomy cutaways. Show a complete, cute doodle baby with a full face; when a
   body part needs explaining, put a simple close-up in a separate round inset beside her (`ductmap` is the reference).
   Labels sit outside the drawing with a leader line, never on top of the art or across an outline. If the anatomy can't
   be drawn cleanly, use an everyday metaphor (a clogged sink for a blocked tear duct). Check this on every frame in step 8.
   **Holding the baby (every series; Kindred on ep246 `kstpov`, 2026-12-30):** no arm, hand or prop ever covers the baby's
   face or head. She sits in front of the adult, not behind the arm. Draw in this order: adult's body, far arm, baby
   (body, then head), then only the near forearm and hand under or across her blanket. Rest her head on the elbow crook
   and start the near arm's path clear of the head circle, with room for any bob. In ep246 the arm was drawn after the
   baby and ran through her head; don't copy the arms from `kstpov` (or ep240's and ep242's holding scenes).
   `frames.py` fails when a large shape covers her face; small hands and other shape overlaps still need a look by eye.
7. **Separate review.** A fresh agent that didn't write the episode re-checks every claim against the sources
   (and food safety or prices where relevant). Apply its fixes. Fill `"verified"` (checked, worksIn, sources,
   claims, review with `"by": "subagent"`). A review that can't confirm the hack = no push.
8. **Checks:** every `tests/test_*.py` passes; `python3 build.py epNNN --dry` passes with no warnings left;
   `python3 scripts/frames.py epNNN` and look at every frame (nothing overlapping, cut off, empty or unreadable;
   emoji render; captions readable). `frames.py` also fails on spacing: content overlapping the caption box or
   reaching into the bottom guard (y > 1660, under the platforms' username and comment bar). Fix and re-check.
   **Quality check before every upload (every series; Kindred, 2026-12-30):** right animation, text properly positioned,
   nothing overlapping. `frames.py` samples every scene about every 0.8 s and fails on labels crossing a shape's outline,
   overlapping texts and parts that spin around the wrong point. Open every `out/frames/qc-sheet-N.png` too and look at
   each frame: wheels and limbs attached, labels inside or clear of their shapes, text not touching a headline or an
   outline. The end-of-scene frames alone are not enough (ep245's mitten labels and ep246's wheels were wrong mid-scene).
   `frames.py` also fails when the baby's face is covered, and when text spills out of its card or pill, is covered by
   something, is under 18 px (labels inside drawings and icons count: enlarge or drop them) or is too pale on its
   background. The GitHub build runs the same check before it renders, so a fault stops the episode there (Kindred,
   2026-12-30: "double check everything" before rendering). Fix the fault; never loosen a limit to get past it.
   Any fault = fix and run it again. Never push an episode that has not passed. Write **Quality check:** (what was
   looked at, what was fixed) in the brief.
9. **Ship:** add a line to `state/topics.md` (and mark the row `done epNNN` in `state/queue.md` if it came from there), commit everything (author Claude, with the session trailer), and push
   to `main`. The push starts the build; nothing else is needed.
10. **Report** (final message of the run): episode id, title, the hack in one line, where it works, and the review
   verdict. If the run stopped at a gate, say which and why.

If GitHub `main` moved, pull with rebase first. Never edit published episodes (`"locked": true`), never touch
`state/schedule.json` or `published.json`, never change secrets or workflows from a scheduled run.

# Dad Lessons automation (scheduled run)

Two scheduled Claude runs a day each make one Dad Lessons episode (`"series": "dl"`, folders `ep201` onward) and push
it; same build, Telegram preview and 30-minute hold as above. **9:57 AM Manila** makes a "Myth or fact?" episode from
`state/dl-myths.md` (posts around 11 AM); **1:57 PM Manila** makes a regular lesson (posts around 3 PM). The fallback
runner below only backs up the 1:57 PM slot.

1. Read `CLAUDE.md`, README "Dad Lessons rules", and `state/dl-topics.md`.
2. **Pick a topic parents actually ask about** (babies 0–24 months): search Reddit (r/beyondthebump, r/NewParents,
   r/daddit, r/ScienceBasedParenting, Philippine parenting threads) and other public forums. Never log in. New topics
   only; skip medicines, doses, fever numbers, treatments, diagnosing. If ep201 doesn't exist yet, it is "Lungad is not
   suka" (spit-up vs vomit).
3. **Research every claim** in official health sources (README list); record a claims table in `briefs/epNNN.md` and
   `"verified"` in episode.json.
4. **Write the episode:** hook (vary it) → dad moment with Kyra (she/her) → lesson (side-by-side when there's a
   confusable term) → red flags with source chips → "Hindi hula. Research 'to." references card → "Para sigurado, si
   pedia pa rin ang best na kausap" + comment ask + "Follow the diary." balanced Taglish ~50/50, numbers and web addresses in English words ("dot", never "tuldok"),
   45–55 s, `"autoPublish": true`.
   **Sound effects:** run `python3 scripts/sfx_from_beats.py epNNN --write` once the scenes are final (see step 5 above).
5. **Fresh components** (follow the **Illustrations** rule in step 6 above), separate-agent review, tests, `--dry` with no warnings, `scripts/frames.py` and a look at
   every frame — exactly as steps 6–8 above (no Clawd).
6. Add a line to `state/dl-topics.md`, commit and push to `main`. Report the episode, the parent question it answers
   (and where it was asked), the main sources and the review verdict, or the gate that stopped the run.

# Stories (Instagram and Facebook, every series; Kindred, 2026-12-30)

Automatic, nothing to do in a run. The build cuts `epNN-story.mp4`: the opening scenes up to the last scene boundary
within 25 s, then the end card (`template/story-end.png`). `publish.py` posts it as a Story on Instagram and Facebook
after the Reels. So keep the answer, the verdict and any advice out of the first two scenes: the teaser ends there.
Upload-Post has no TikTok Story option, YouTube ended Stories in 2023, and the API can't add link stickers.
A failed Story is only a note on Telegram. The repository variable `STORIES=false` turns them off.

# After the push: make sure it posts (every scheduled run, both series)

GitHub runs the 10-minute `poll` schedule only when it has room (on 2026-12-07 it ran 4 times in 14 hours), so a
queued episode can sit past its 30-minute hold. The run that pushed the episode sees it through instead; this costs
no Actions minutes, and `poll.py` still honors `hold epNN` and `pause` before it posts anything.

1. **Wait for the build.** Every 2–3 minutes (bash `sleep`, at most 9 minutes per call), check
   `gh api "repos/ikindred/dev-dad-diary/actions/runs?branch=main&per_page=5" --jq '.workflow_runs[] | [.name, .status, .conclusion, .head_sha[0:7]] | @tsv'`
   for the `build` run of your commit. Give up after 20 minutes. If it failed, report that (Telegram already got the
   failure link) and stop.
2. **Wait out the hold.** `git fetch origin main` and read `state/autopost.json` from `origin/main`: your episode is
   `"queued"` with a `"due"` time. Sleep until 1 minute after `due`.
3. **Start the poller:** `gh api -X POST repos/ikindred/dev-dad-diary/actions/workflows/poll.yml/dispatches -f ref=main`.
   Never dispatch `publish.yml` yourself.
4. **Confirm.** After 2 minutes, fetch again: the episode should be `"posted"` (or `"held"` if Kindred replied hold,
   or still `"queued"` while `"paused"` is true; both are fine, stop). If it's still `"queued"` and not paused,
   dispatch the poller once more and check again after 2 minutes.
5. Add to the final report when it posted (Manila time) or why it didn't.

# Fallback runner (GitHub Actions)

`.github/workflows/episode-fallback.yml` checks each slot about an hour after it (6:52 AM, 3:12 PM, 7:58 PM Manila).
If that slot's topic line was already pushed (`state/topics.md` or `state/dl-topics.md`), it stops in seconds. If
not, Claude Code makes the episode in Actions from `automation/prompts/<slot>.md` (same rules as above), starts
`build.yml`, waits out the hold and starts `poll.yml`. "Run workflow" with a slot (and `force`) makes one on demand.
It needs the repo secret `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`) or `ANTHROPIC_API_KEY`.
