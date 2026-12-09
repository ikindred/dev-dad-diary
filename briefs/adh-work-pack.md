<!-- Copied from the claude.ai Project doc episodes/adh-work-pack.md (2026-12-10) so scheduled runs can read it.
     Queue order and status live in state/queue.md. Numbers, components and narration here are a starting point:
     the run still picks the next free number, makes fresh scene types, keeps narration under ~1,100 characters and
     re-checks every claim against the docs. -->

# AI Dad Hacks — Work Pack (5 episodes, drafted 2026-12-09)

New lane: **WFH dad / work** (logged as `work-from-home parent`). Same series rules: hooks rotate, fresh components, Clawd in every scene, narration names Claude only (these hacks are Claude-only features, so no "or ChatGPT"). Third-party apps (ElevenLabs, Gmail, Notion, GitHub) appear in words only, no logos.

---

## W1 — "Nasa pedia kami, pero nagko-code pa rin ako" (Remote Control)
**Hook:** "watch this" cold open
**Where it works:** Claude Code CLI v2.1.51+, Desktop app Code tab, or VS Code extension → Claude app (iOS/Android) Code tab or claude.ai/code. Pro, Max, Ultra, Team, Enterprise (Team/Enterprise: Owner turns it on). No API keys. Computer must stay on and `claude` keeps running.

**The hack (caption):**
```
At your desk, inside the project folder:
  claude remote-control        # or /rc inside a running session
Press spacebar → QR code → scan with the Claude app.
Outside: Claude app → Code tab → open the session.
Send messages, approve steps, attach a screenshot — it all runs on your own machine.
```

**Scenes (proposed components):**
```
cold    phonepeek    Phone in hand, waiting-room chairs doodle, terminal text scrolling ON the phone · Clawd peek
desk    qrbeam       Laptop at home shows QR → beam to phone · "claude rc" chip · Clawd think
steer   approvetap   Phone card "Edit 3 files?" → thumb taps Allow · progress ticks · Clawd cheer
truth   laptopawake  Laptop at home with "STAY ON" sticky + plug icon · Clawd point
cta     outro        "Saan ka last nag-code outside?" · Follow the diary · Clawd wave
```

**Narration (eleven_v4, Taglish):**
```
Watch this. Nasa clinic kami ng pedia, pila pa ng thirty minutes.
Pero yung code ko? Tumatakbo pa rin. Sa bahay.
Before umalis, sa terminal: claude remote-control. Pindot ng spacebar, may QR code.
Scan sa Claude app. [chuckles] Ayun, nasa phone ko na yung session.
Si Claude, nagtanong: "Edit three files?" Tap, allow. Tuloy ang trabaho.
Pwede rin akong mag-send ng screenshot ng bug, from my phone.
Isang catch lang: dapat naka-on yung laptop sa bahay. Doon talaga tumatakbo.
Works on Claude Pro and up. Setup is in the caption.
Saan ka last nag-code outside the house? Comment below.
And follow the diary.
```

**Sources:** https://code.claude.com/docs/en/remote-control · https://code.claude.com/docs/en/mobile

---

## W2 — "Sarado na laptop ko. Si Claude, nagko-code pa." (Cloud sessions)
**Hook:** bold claim
**Where it works:** Claude app Code tab, claude.ai/code, Desktop app (Cloud), or `claude --cloud`. Pro, Max, Team; Enterprise with premium or Chat + Claude Code seats. Repo on GitHub (Claude GitHub App or `/web-setup`).

**The hack (caption):**
```
Claude app → Code tab → pick your GitHub repo → type the task:
  "Fix the date format bug on the invoice page. Add a test. Open a branch."
Close the app. It keeps running in the cloud.
Come back later → review the branch → create the PR.
```

**Scenes:**
```
claim   lidshut      Laptop lid slams shut · "Still coding…" stamp · Clawd smug
kick    repopick     Phone: repo list → task typed one-handed, baby on the other arm · Clawd type
away    strollerwalk Stroller walk doodle, phone in pocket, cloud with gears turning above · Clawd stroll
back    branchcard   Notification → "branch pushed" card → diff glance → PR button · Clawd cheer
cta     outro        "Anong task ang ipapasa mo?" · Follow the diary · Clawd wave
```

**Narration:**
```
Sarado na laptop ko. Pero si Claude? Nagko-code pa rin.
Isang kamay si Kyra, isang kamay yung phone. Claude app, Code tab, pili ng repo.
Type ko lang: fix the date bug sa invoice page, add a test, open a branch.
Tapos? Bulsa. Lakad muna kami ni Kyra.
Tumatakbo siya sa cloud, hindi sa laptop ko. Kaya kahit sarado, tuloy.
[happy sigh] Pagbalik namin, may branch na. Check ko lang yung changes, then PR.
Kailangan naka-GitHub yung repo, at Claude Pro or higher.
Anong task ang ipapasa mo kay Claude? Comment below.
And follow the diary.
```

**Sources:** https://code.claude.com/docs/en/claude-code-on-the-web · https://code.claude.com/docs/en/web-quickstart · https://claude.com/changelog/claude-code-cloud-sessions-generally-available

---

## W3 — "Ilang apps ang binubuksan mo every morning?" (Connectors)
**Hook:** question to the viewer
**Where it works:** Claude app / claude.ai / Desktop. Customize → Connectors (or Settings → Connectors) → connect Gmail, Google Calendar, Notion. Google Calendar/Gmail docs say Pro, Max, Team, Enterprise; Team/Enterprise need an Owner to enable. Claude reads email text, not images or attachment contents.

**The hack (caption):**
```
Connect Gmail, Google Calendar and Notion once. Then every morning:
  "Check my calendar today, unread client emails since yesterday,
   and my Notion tasks due this week.
   Give me: 3 things to do first, anything I'm late on, and draft replies I can review."
Claude drafts — you review before anything is sent.
```

**Scenes:**
```
ask     tabcount     Counter flips: Gmail, Calendar, Notion, Slack… "7 tabs before coffee" · Clawd dizzy
plug    plugstrip    Doodle power strip, app names (words only) plugging into Claude · Clawd plug
brief   morningcard  One card: Top 3 · Late on · 2 draft replies · Clawd read
review  draftcheck   Thumb hovers "Send?" → dad edits one word first · Clawd nod
cta     outro        "Ilang tabs mo every morning?" · Follow the diary · Clawd wave
```

**Narration:**
```
Ilang apps ang binubuksan mo every morning? Ako dati, pito. Bago pa mag-kape.
Ngayon, isa na lang: Claude.
Naka-connect na yung Gmail, Calendar, at Notion ko.
Tanong ko lang: ano'ng meetings ko today, sinong client ang nag-email, ano'ng tasks due this week.
[chuckles] Isang sagot. Top three na uunahin, ano'ng late na, plus draft replies.
Pero ako pa rin ang nagse-send. Basa muna, edit kung kailangan.
Setup is once lang, sa Connectors. Claude Pro and up.
Ilang tabs ang bukas mo every morning? Comment below.
And follow the diary.
```

**Sources:** https://support.claude.com/en/articles/11176164 · https://support.claude.com/en/articles/10166901 · https://claude.com/docs/connectors/google/calendar · https://claude.com/docs/connectors/overview

---

## W4 — "Hindi ako 'to. Pero script ko 'to." (Other AI tools via MCP: ElevenLabs)
**Hook:** result first (play the generated voice line first)
**Where it works:** Claude app / claude.ai → Settings → Connectors → Add custom connector (ElevenLabs remote MCP URL from their docs), or the ElevenLabs connector in the Connectors directory. Claude Code: `claude mcp add --transport http elevenlabs <url>`. Needs ElevenLabs credits. **Reviewer to confirm:** directory listing vs custom connector, and plan requirements for custom connectors.

**The hack (caption):**
```
Connect ElevenLabs to Claude once (Connectors → ElevenLabs, or Add custom connector).
Then:
  "Write a 20-second Taglish intro for my video about X,
   then generate it with my ElevenLabs voice."
Claude writes it, ElevenLabs voices it — same chat. Uses your ElevenLabs credits.
```

**Scenes:**
```
result  waveplay     Big waveform plays first, "Hindi ako 'to" stamp · Clawd shh
reveal  twobrains    Claude (script pad) + voice app (words only) linked by an MCP cable doodle · Clawd connect
make    scriptsay    Script lines typewrite → turn into waveform bars · Clawd conduct
why     handoff      Old way: copy → paste → download → upload (4 arrows) vs new: 1 arrow · Clawd cheer
cta     outro        "Anong AI tools ang gamit mo sa work?" · Follow the diary · Clawd wave
```

**Narration:**
```
[short pause] Yung boses na narinig mo? Hindi ako 'yon. Pero script ko 'yon.
Si Claude ang sumulat. Yung ElevenLabs ang nagsalita.
Hindi na ako nagco-copy-paste between apps. Naka-connect na sila.
Sa Claude, Connectors, add ElevenLabs. Isang beses lang.
Tapos sabihin mo lang: write a twenty-second intro, then voice it.
[chuckles] Isang chat, may script at audio na.
Ganito rin sa Figma, Notion, Supabase. Ito yung MCP: Claude, naka-connect sa ibang tools mo.
Kailangan mo ng ElevenLabs credits. Setup is in the caption.
Anong AI tools ang gamit mo sa work? Comment below.
And follow the diary.
```

**Sources:** https://elevenlabs.io/docs/eleven-api/resources/mcp-server · https://elevenlabs.io/blog/elevenlabs-mcp-in-claude · https://code.claude.com/docs/en/mcp

---

## W5 — "Isang araw ko, isang Claude" (recap: how I use Claude for all of work)
**Hook:** sweet/funny baby moment (Kyra grabs the phone mid-standup)
**Where it works:** recap of W1–W4; each beat says where (connectors, Code tab, Remote Control). No new claims beyond those episodes.

**Scenes:**
```
moment  babygrab     Tiny hand grabs phone during "standup" · Clawd giggle
am      clockstrip   7AM morning brief · 9AM Claude Code at desk · 2PM pedia + Remote Control · 6PM cloud task while dinner · Clawd follows the clock
stack   toolstack    Stack of word-cards: Claude app, Claude Code, connectors, MCP · Clawd stack
rule    stillme      "Claude drafts. Ako ang nagre-review." card · Clawd nod
cta     outro        "Alin ang gusto mong i-deep dive?" · Follow the diary · Clawd wave
```

**Narration:**
```
[laughs] Standup ko 'yan, kinuha ni Kyra yung phone.
Ganito talaga trabaho ng WFH dad. Kaya halos lahat, may Claude.
Seven a.m., isang tanong lang: calendar, emails, tasks. Tapos na ang morning check.
Nine a.m., sa desk, Claude Code sa project ko.
Two p.m., nasa pedia kami. Tuloy pa rin yung session, sa phone na.
Six p.m., nagluluto. May cloud task na tumatakbo, may branch na pagbalik ko.
Pero isang rule: si Claude ang gumagawa ng draft. Ako pa rin ang nagre-review.
Alin dito ang gusto mong i-deep dive? Comment below.
And follow the diary.
```

---

## Notes for the reviewer
- W1/W2 "Pro and up" covers Pro, Max (and Ultra for W1), Team, Enterprise — check wording against docs on build day.
- W3: Google Workspace help article and the Calendar docs page differ on plan availability; the narration claims "Pro and up" (the stricter one).
- W4: if the ElevenLabs connector is in the directory, simplify the caption to "Connectors → ElevenLabs". Don't show the API key on screen.
- W5 mentions a pedia visit only as a place; no health claims.
- All: no real client names, emails or repos on screen; use doodle placeholders.
