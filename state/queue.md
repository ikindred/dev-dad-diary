# AI Dad Hacks topic queue (Kindred's picks)

EVENING runs check this file first (moved from the morning run on 2026-12-21, when the morning slot became a Dad Lesson) (AUTOMATION.md step 2). Take the first row with status `queued`, use its section in
`briefs/adh-work-pack.md` (W rows), `briefs/adh-kindred-picks.md` (K rows) or the brief file named in the row (B and F rows) as the brief, and when you ship it set its status to `done epNNN` in the same commit as the
`state/topics.md` line. When no row is `queued`, go back to the normal lane rotation.

Queued topics are Kindred-approved exceptions to two step-2 rules only: they may need a paid Claude plan (Pro or
higher), and W1/W2 involve a coding workflow (terminal command, GitHub repo). Every other gate still applies: research
each claim in official docs, separate review, fresh components, tests, `build.py --dry`, frames. The plan and setup
go in the caption, and the narration says the plan out loud (e.g. "Claude Pro and up"). If the review can't confirm
the hack, mark the row `blocked: <reason>`, skip to the next `queued` row, and make that one instead.

The lane for these is `work-from-home parent`. The lane rotation continues from the last non-queue episode
afterwards.

| Order | Pick | Hack | Hook | Status |
| --- | --- | --- | --- | --- |
| 0.05 | B1 | Claude custom Home Screen widget (beta, Pro/Max/Ultra, iOS 26.4+ / Android 12+): one prompt → a bills board (rent, amortization, car, Meralco, water, internet, credit cards, subscriptions) sorted by days left, manual vs auto-debit, Paid button; starter explainer of how widgets work. Brief: `briefs/adh-widget-bills.md` (lane: money & budget) | bold number | done ep123 |
| 0.1 | C1 | ElevenLabs part 2: Claude writes a lullaby with Kyra's name, ElevenLabs composes the music in the same chat (needs the full custom connector `https://api.elevenlabs.io/v1/mcp`: the directory version has no music; uses ElevenLabs credits) | result first (play the lullaby) | skipped: Kindred, 2026-12-13 |
| 0.2 | C2 | Spotify connector: describe the vibe ("Kyra's 2 PM nap, soft, no lyrics") and Claude builds the playlist in Spotify (Claude Free/Pro/Max; vibe playlists need Spotify Premium) | result first | done ep118 |
| 0.3 | C3 | Canva connector: Kyra's monthsary card or a birthday invite designed from one chat message and exported (check the plan needed for connectors) | result first | done ep120 |
| 0.4 | C4 | Built-in skills: Claude makes a real Excel baby-expense tracker with working formulas from a photo of receipts (any plan; Settings > Capabilities > Code execution and file creation) | bold claim | done ep122 |
| 0.5 | C5 | Notion connector: one chat turns into a shared family page (Kyra's schedule, who does what) that both parents edit | result first | done ep125 |
| 1 | W1 | Claude Code Remote Control: keep a local session going from the phone while out (pedia waiting room) | "watch this" cold open | done ep111 |
| 2 | W3 | Connectors (Gmail, Google Calendar, Notion): one morning prompt → top 3, what's late, draft replies to review | question to the viewer | skipped: too close to ep113 (Claude Duet morning brief, posted 2026-12-11); set back to queued to make it anyway |
| 3 | W2 | Claude Code cloud sessions from the Claude app Code tab: task runs with the laptop closed, branch ready after | bold claim | done ep114 |
| 4 | W4 | Other AI tools via MCP: ElevenLabs connector, Claude writes the script and voices it in the same chat | result first | done ep116 |
| 5 | W5 | Recap: a WFH dad's workday with Claude (W1–W4 on a clock), no new claims | sweet/funny baby moment | done ep127 |
| 5.1 | F1 | Claude dictation now takes Tagalog (new 2026-12-17, Free plan): ramble tomorrow's errands in Tagalog → a sorted to-do list split between both parents. Brief: `briefs/adh-fresh-pack.md` (lane: parent teamwork) | bold claim | done ep129 |
| 5.2 | F2 | Quick write in the Claude desktop app (new 2026-12-17, Free plan): hold a key, talk, and the client reply lands in the box. Brief: `briefs/adh-fresh-pack.md` (lane: work-from-home parent) | "watch this" cold open | done ep131 |
| 5.3 | F3 | "Scam ba 'to?": screenshot a shady parcel text → Claude explains the red flags and how to verify officially; never a verdict. Ship before 2026-12-25. Brief: `briefs/adh-fresh-pack.md` (lane: home logistics) | question to the viewer | done ep133 |
| 5.4 | F4 | Claude + CarPlay for work: stuck in traffic with a client waiting, talk the concern through (short answers, one question at a time), have Claude make a one-page doc by voice (beta, Pro and up), check the grocery list, review once parked. Not a Christmas topic. Full script: `briefs/adh-carplay.md` (lane: work-from-home parent). Slotted for the 2026-12-20 evening run | bold claim | done ep132 |
| 6 | K1 | Palengke run with voice mode: Claude lists ingredients for a typical Filipino ulam, he adds a few items, then at the palengke he says each item as he picks it up (kangkong, dahon ng ampalaya…) and Claude keeps track of what's done and what's still missing (lane: meals & grocery; Kindred's real workflow) | result first | done ep135 |
| 7 | K2 | Claude for client and dev work: research the Claude skills and plugins (and connectors) that make his freelance client work easier, and show the best ones in use, explaining each Claude feature on the way (lane: work-from-home parent) | bold claim | done ep136 |
| 8 | K3 | Claude on an Amazon Echo Dot (Alexa) through an open-source GitHub project, connected to his smart appliances, so he can ask Claude for statuses or anything hands-free during chores or while holding Kyra (lane: home logistics). Research the repo first; ship only if the setup is confirmed to work, with the setup and any costs in the caption | "watch this" cold open | blocked: no Claude Alexa project could be confirmed to work today (closest, an Alexa skill to Home Assistant Assist, is "very early alpha", names no Claude support, needs an Alexa-hosted skill + Home Assistant inside Alexa's 8 s limit, no license); evening run 2026-12-24 |

C rows are the "Claude + another app" format that worked best on TikTok (ep116, ElevenLabs): open on the result, show the one-time connect step, then the one prompt, and say the plan or credits needed. Make them before W and K rows. See `briefs/adh-connector-pack.md`.

If the hook in a row matches either of the last two episodes' hooks, pick another style from AUTOMATION.md step 4
and note it in the brief.
