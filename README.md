# Dev Dad Diary

Short vertical videos about building apps while raising a baby. This repo turns a script file into a finished
video, sends it to Telegram for review, and posts it to Facebook, Instagram and TikTok when approved, through Buffer
or Upload-Post per network (`PUBLISH_ROUTES`). YouTube Shorts post automatically when YouTube is routed to
Upload-Post; otherwise YouTube is uploaded by hand.

```
episodes/epNN/episode.json  --push-->  build workflow  -->  Telegram: video + review text
                                                                    |
              reply "approve epNN" (or "now", a time, a batch)  <---+
                                                                    v
                   poll workflow (every ~10 min) --> publish workflow --> Supabase bucket --> Buffer or Upload-Post
                                                                    |              (PUBLISH_ROUTES) --> FB / IG / TikTok / YouTube
                                                                    \--> cleanup workflow deletes the bucket copy
                                                                         3 days after the last scheduled post
```

## Standing facts

- **Kindred's baby is a girl.** Use she/her in every script, caption and post text. This applies to `voice.text`,
  scene captions, `caption` and everything under `posts` in `episodes/epNN/episode.json`, and to the briefs.
- **Tone.** Warm, dry and self-deprecating: a tired dev dad telling the truth in short lines. Concrete details
  (a 2:58 a.m. feeding) beat slogans. Jokes come from the situation, never from hype or "hustle" talk.
  (Written down from how ep01 reads; edit this section if the voice should change.)
- **Language.** Each episode is either **English** or **Taglish** (Tagalog and English mixed, the way people
  actually talk). Pick one per episode and say which in the brief. For Taglish, write the spoken text the way it
  should be said, and use `{"say": ..., "show": ...}` captions when the on-screen spelling should differ from the
  spoken one. Voice model: ElevenLabs `eleven_multilingual_v2`.
  Taglish here means balanced, about 50/50 English and Tagalog (Kindred, 2026-12-18). Say web addresses in English words: `{"say": "claude dot ai",
  "show": "claude.ai"}`. A bare "claude.ai" in spoken text gets read as "claude tuldok ai".
- **Audio tags.** Minimal and natural, the way ElevenLabs uses them: about 3 to 5 per film, at most one per scene,
  a different one each time, and only plain reactions such as `[sighs]`, `[thoughtful]`, `[chuckles]`, `[laughs]`,
  `[clears throat]`. No stacked directions like `[excited, quick pace]`. The build warns (never fails) when an episode
  breaks this, and the warning shows in the Telegram review.
- **What chat adds.** A chat session (Claude) only adds or edits files under `episodes/` and `briefs/`. It does not
  touch code, workflows, `schedule.json` or `state/`. Only the workflows write `state/` and `published.json`.

## Telegram commands

Reply to the bot in the configured chat. Anything that is not a command is saved to `ideas.md`.

| Message | What happens |
| --- | --- |
| `approve epNN` | Posts at the **recommended slot** per platform (see `schedule.json`). |
| `approve epNN now` | Posts immediately (Buffer `shareNow`, or an Upload-Post upload polled until it is done). Outside its upload window, YouTube is booked for the next free slot instead (see Schedule). |
| `approve epNN YYYY-MM-DD HH:mm` | Posts at that **Manila time** on every routed platform. Past times are refused with a reply. |
| `approve epNN epMM ...` | Batch: each episode takes the next free slots, so they stagger one per platform per day. Send a batch as one message. A time or `now` is not allowed with a batch. |
| `reject epNN: note` | Opens a GitHub issue titled `Rejected: epNN` carrying the note. |
| `hold epNN` | Stops a queued auto-post (see below); the episode then waits for `approve`. |
| `pause` / `resume` | Stops / restarts every auto-post. |

The review message that arrives with each build shows the exact text per platform, the recommended times it would
use, the YouTube title and description, any warnings, and these formats. The confirmation after publishing lists
platform and local time per post, with `(upload-post)` after posts made through Upload-Post. An explicit time or `now` is always honored: if it breaks a rule (a second post
on the same day, a weekend) the confirmation adds a one-line note, for example `Note: 2nd Instagram post on Fri Dec 4.`

### Auto-post (scheduled AI Dad Hacks)

An episode with `"autoPublish": true` (the scheduled runs set it, see `AUTOMATION.md`) is queued after its build:
the bot says when it goes out, and 30 minutes later `poll.py` publishes it with `now` unless you replied
`hold epNN` or `pause`. State is `state/autopost.json`. Episodes without the flag still wait for `approve`.

TODO: a `now` post through Upload-Post that is still unfinished after about 5 minutes of polling is recorded in
`published.json` with `"status": "processing"` (the confirmation says `still processing`), so a rerun never posts it
twice. Nothing checks it again yet: `poll.py` should re-check those `request_id`s
(`GET /api/uploadposts/status?request_id=...`), report the final result to Telegram and clear the status.

## Schedule

`schedule.json` is read at publish time:

```json
{"timezone": "Asia/Manila", "slots": {"facebook": "08:00", "instagram": "12:00", "tiktok": "20:00"},
 "max_per_platform_per_day": 2, "skip_weekends": false,
 "now_windows": {"youtube": {"from": "16:10", "to": "22:30", "slots": ["16:20", "17:10"], "max_per_day": 7}}}
```

These rules only drive **recommended** times: the next free slot per platform, later than now, not on a skipped
weekend, with fewer than `max_per_platform_per_day` posts already on that local day. Booked posts live in
`state/schedule.json` (written by the publish workflow, committed to the repo), so a batch or a later episode
staggers correctly. Times in state files are UTC; messages show the `timezone` above.

`now_windows` covers "now" posts, auto-posts included. Upload-Post shares one daily YouTube quota between all its
customers; it resets at midnight Pacific (4 PM Manila) and is often gone by morning. A "now" post outside the window
goes out on the other networks at once, and that network is booked for the next free slot, up to `max_per_day` posts a
day. An explicit time ignores the window.

## `episodes/epNN/episode.json`

An episode is 1 to 16 scenes, in any order, each one of seventeen types (`hook`, `day`, `app`, `cta`, `list`, `quote`,
`compare`, `stat`, `code`, `steps`, `chart`, `chat`, `title`, `counter`, `storybook`, `payoff`, `outro`). The last six
are the scenes of the approved AI Dad Hack #1 look; they pace their own animation across the scene and need no beats. Length follows the narration: a 25-second script makes a 25-second film,
a 2-minute script a 2-minute one, and the music bed loops to cover it. A typical film opens with a `hook` and closes with a `cta`. `build.py` checks every scene's shape
before paying for any voice, and the error names the scene and the field, for example
`scene list (list): items[0].text is 31 characters, the limit is 30 (it would overflow the frame)`.

Top level:

| Field | Required | Meaning |
| --- | --- | --- |
| `number` | yes | Integer episode number. |
| `title` | yes | Used as the post text when there is no `caption` or `posts` block, and as the default YouTube title. |
| `music` | yes | `{"file": "music/lofi-bed.mp3", "volume": 0.09, "fadeIn": 0.6, "fadeOut": 1.5}`; file is under `template/assets/`. |
| `scenes` | yes | 1 to 16 scenes of the types below. |
| `sfx` | yes | `[[name, time, volume], ...]`. Names: `whoosh key pop tick tock success ding page scribble scribble-short rattle boing sparkle stamp zip blip` (the last seven come from `scripts/gen_sfx_extra.py`; `zip` is a data packet leaving, `blip` one landing) and the motion sounds `count count-2 count-3 count-4 fill fill-long drain hum ring swish plop bubble` (from `scripts/make_sfx.py`, see Sound effects). `time` is absolute seconds or an anchor (below). Use `[]` for none. |
| `duration` | explicit timing only | Film length in seconds. |
| `caption` | no | One post text for every platform. Falls back to `title`. |
| `next` | no | Tiny Toes only. What the ending teases: `{"topic": "sleep tracking", "prop": "sleep"}`. The last scene must show that prop, and the next episode's first scene must bring it back (see Visual continuity). AI Dad Hacks episodes never tease the next one. |
| `posts` | no | Per-platform post text, see below. |
| `thumbnail` | no | `{"headline", "command", "cards", "note"}`, all optional: headline (same `*teal*` / `_italic_` markup; defaults to the first scene headline, then the title), a terminal line, up to 3 `[label, value]` cards, a ✓ note. Rendered to `out/epNN-thumbnail.jpg` and burned into frame 0 of the mp4, so TikTok and Instagram (which default the cover to frame 0) show it. Upload the jpg to YouTube Studio for the Short. |
| `voiceTakes` | no | `"single"` (channel default): the whole script is voiced in **one** ElevenLabs request and cut into scenes halfway through the pauses, so tone and pace carry across scenes. `"scene"`: one request per scene (the old behavior). |
| `voiceFile` | no | Your own recording, e.g. `"my-take.mp3"` next to `episode.json`. It replaces ElevenLabs voicing: the build aligns it to the script with ElevenLabs forced alignment, then cuts it per scene. Tags in the script are skipped when aligning. |
| `voiceModel` | no | `"eleven_multilingual_v2"` (default), `"eleven_v3"` or `"eleven_v4"`. Only `eleven_v3` and `eleven_v4` read **audio tags** such as `[excited]`, `[laughs]`, `[warmly]` or `[Quick, light, playful pace]` as delivery directions; other models would say them aloud, so the build refuses tags without it. A tagged caption must be `{"say": "[excited] text", "show": "text"}`. |
| `voiceSettings` | no | Delivery for every take. With `eleven_multilingual_v2`: any of `{"speed": 0.7–1.2, "stability": 0–1, "similarity": 0–1, "style": 0–1}` (lower stability and higher style sound livelier, speed above 1 talks faster). With `eleven_v4`: `{"stability": 0–1, "similarity": 0–1}`; set pace and emotion with audio tags. With `eleven_v3`: only `{"stability": 0, 0.5 or 1}` (creative, natural, robust). Left out, the channel defaults apply. Changing the model or settings re-voices the episode. |
| `series` | no | `"tt"` = Tiny Toes (default, teal `TINY TOES #NN` pill), `"adh"` = AI Dad Hacks (ink pill, Clawd), `"dl"` = Dad Lessons (coral pill, research footer). All use the **doodle** look: Shantell Sans, ink-outlined cards, the laptop-and-heart logo top left, the series pill top right, two-line ink captions, top safe zone, and a bottom guard (nothing readable below y 1660: captions end at y≈1620, the Dad Lessons footer just under them). Each scene's main object (card, phone, chart) snaps up to sit 80 px under its headline. Tiny Toes EP 01 and EP 02 keep the original **kinetic** look they were posted in. |
| `theme` | no | Overrides the look of the series: `"kinetic"` or `"doodle"`. Normally left out. |
| `seriesNumber` | no | The number on the series pill (episodes are numbered per series). Defaults to `number`. |
| `locked` | no | `true` marks a published episode: `build.py` and the build workflow refuse to rebuild it. Set it to `false` to rebuild on purpose. |

Every scene has `id` (unique, lowercase, `[a-z][a-z0-9]*`, names the voice file), `type`, `captions`, plus the
fields of its type. Timing is **explicit or derived**, one per episode, never mixed:

- **Explicit** (ep01): each scene has `"start"` and `"voice": {"start", "text"}`, captions are
  `[start, end, "text"]`, and the episode has `duration`. `voice.text` is what ElevenLabs speaks.
- **Derived** (new episodes): scenes have no `start` and no `voice`; captions are `"text"` or
  `{"say": "spoken", "show": "on screen"}`. The spoken captions, joined, are the script. Scene starts, caption times
  and `duration` come from the ElevenLabs character timestamps of each take. Keep each caption to about 40 characters:
  the caption pill is one line.

Every scene of a derived episode may also set `"hold"`: the scene stays up at least that many seconds, even when its
narration is shorter (its last caption stays with it).

In the doodle theme captions wrap to two lines in ink boxes, and `*words*` in a caption's `show` text turn amber:
`{"say": "Tulog in six minutes. Toothbrush tomorrow, sana.", "show": "Tulog in six minutes. *Toothbrush tomorrow, sana.*"}`.

Headline markup: `*words*` renders teal, `_words_` renders as an accent (coral Shantell in the doodle theme, serif italic in kinetic).

**Beats and anchors.** A beat is any key named `at` or ending in `At`. It is seconds from the scene start
(`1.5`), or a caption anchor: `"c2"` / `"c2+0.35"` = start of that scene's caption 2, plus seconds. In a derived
episode, anchor beats to captions so the animation follows the real voice take; an anchor past the last caption is an
error. An `sfx` time is absolute seconds, or `"list"` / `"list-0.15"` / `"list.c1+0.1"` = that scene's start, or its
caption 1, plus seconds.

### Clips: OpenMotion and HyperFrames footage

Any scene can carry up to 3 video clips from `episodes/epNN/clips/` (mp4, webm or mov, 25 MB each at most). They
play muted over the scene and under the progress bar, brand and captions; sound stays with `sfx` and the music bed.

```json
"clips": [{"file": "thermo.mp4", "at": "c1", "endAt": "c3", "place": "card", "from": 0}]
```

| Field | Meaning |
| --- | --- |
| `file` | File name in the episode's `clips/` folder. |
| `at`, `endAt` | Beats. Defaults: the scene start and the scene end. A clip that runs out first ends early. |
| `place` | `"card"` (default): a 900x900 rounded card in the content area, so leave that area of the scene light. `"full"`: covers the whole frame. `"char-l"`, `"char-c"`, `"char-r"`: a transparent character (a Clawd act) standing just above the captions, left, centre or right. |
| `x`, `y`, `w` | Character clips only: exact top-left corner and width in frame pixels (1080x1920), instead of the three standard spots. |
| `from` | Seconds into the file to start from (default 0). |

Where clips come from:

- **OpenMotion** (macOS arm64 or Windows 11 only, so it never runs in CI): make the shot in the local Studio, export
  MP4 at 1080x1080 for `card` or 1080x1920 for `full`, keep it a few seconds, and commit it to `episodes/epNN/clips/`.
- **HyperFrames** (the engine this repo already renders with): build a catalog block or a small composition in its own
  folder, render it with `npx hyperframes@0.10.10 render <folder> --output episodes/epNN/clips/name.mp4`, and commit
  the mp4.

Pushing a new or changed file in `clips/` rebuilds that episode, the same as editing `episode.json`.

### Scene types

All eleven fit 1080x1920 with the same fonts, colors and caption pills. Text limits keep a line from overflowing.

#### `hook`: headline plus a typed terminal line

| Field | Meaning |
| --- | --- |
| `headline` | Big headline. |
| `command` | The line typed into the terminal. |
| `termAt`, `typeAt` | Beats: terminal appears, typing starts. |
| `output`, `outputAt` | Optional second terminal line (28 characters) and when it prints. A time in it, like `expires in 1:59:59`, counts down second by second until the scene ends. |

```json
{"id": "hook", "type": "hook", "headline": "I built an app *for my* _baby_", "command": "git commit -m \"new baby\"",
 "captions": ["I just shipped an app.", "Not for a client. For my baby."], "termAt": "c0+1.3", "typeAt": "c1"}
```

#### `day`: timeline lanes and an empty sleep lane

| Field | Meaning |
| --- | --- |
| `headline` | Headline. |
| `lanes` | `[{"name", "sub", "color", "blocks": [[startHour, endHour], ...], "at"}]`: one row each, blocks drawn on a 24 h track. |
| `sleep` | `{"name", "sub", "text", "at", "textAt"}`: the dashed lane that stays empty. |

```json
{"id": "day", "type": "day", "headline": "My day, _honestly_",
 "captions": ["Day job, nine to six.", "Freelance in the gaps.", "Dad duty, all of it.", "Sleep? Still pending."],
 "lanes": [{"name": "Day job", "sub": "9am – 6pm", "color": "var(--teal)", "blocks": [[9, 18]], "at": "c0"},
           {"name": "Freelance", "sub": "in between", "color": "var(--amber)", "blocks": [[7, 8.5], [19, 21.5]], "at": "c1"},
           {"name": "Dad duty", "sub": "all of it", "color": "var(--coral)", "blocks": [[0, 24]], "at": "c2"}],
 "sleep": {"name": "Sleep", "sub": "pending", "text": "…someday", "at": "c3", "textAt": "c3+0.8"}}
```

#### `app`: phone mockup with taps, two parents and a struck-through bubble

| Field | Meaning |
| --- | --- |
| `headline` | Headline. |
| `name`, `sub` | App name and tagline on the phone. |
| `buttons` | Button labels (a 2-column grid). |
| `taps` | `[{"button": index, "label", "time", "at"}]`: a tap on a button adds a log row. |
| `parents` | `[[name, status], [name, status]]`, with beat `parentsAt`. |
| `bubble` | `{"text", "at", "strikeAt", "dimAt"}`: speech bubble that gets struck out then dimmed. |

```json
{"id": "app", "type": "app", "headline": "So I built _Tiny Toes._", "name": "Tiny Toes", "sub": "one tap, logged",
 "captions": ["So I built Tiny Toes.", "One tap, logged.", "Feeding at 2:58 a.m.", "Mom and Dad, synced.", "No more \"did you feed her yet?\""],
 "buttons": ["Feed", "Sleep", "Diaper", "Milk"],
 "taps": [{"button": 0, "label": "Feed", "time": "2:58 am", "at": "c2"}],
 "parents": [["Mom", "synced"], ["Dad", "synced"]], "parentsAt": "c3",
 "bubble": {"text": "“Nagpadede ka na ba?”", "at": "c4", "strikeAt": "c4+1.2", "dimAt": "c4+1.6"}}
```

#### `cta`: call to action

| Field | Meaning |
| --- | --- |
| `headline` | Headline. |
| `sub` | The handle, large. |
| `small` | Small print under it. |
| `subAt`, `smallAt` | Beats. |

```json
{"id": "cta", "type": "cta", "headline": "Follow the _diary_", "sub": "@devdaddiaryph", "small": "Building it in public, every week",
 "captions": ["This is Dev Dad Diary.", "Building it in public, every week.", "Follow the diary."], "subAt": "c1", "smallAt": "c2"}
```

#### `list`: numbered cards that slide in one by one

| Field | Meaning |
| --- | --- |
| `headline` | Headline. |
| `items` | 2 to 5 objects: `{"text": up to 30 chars, "sub": optional, up to 40 chars, "at": beat}`. Numbered 1..n in order. |

```json
{"id": "list", "type": "list", "headline": "What I *log* every night",
 "captions": ["Every night I log three things.", "Feedings.", "Diapers.", "Who is on shift."],
 "items": [{"text": "Feedings", "sub": "2:58 a.m., again", "at": "c1"},
           {"text": "Diaper changes", "at": "c2"},
           {"text": "Who is on shift", "sub": "Mom and Dad, synced", "at": "c3"}]}
```

#### `quote`: big serif pull-quote, revealed word by word

| Field | Meaning |
| --- | --- |
| `quote` | The quote, up to 110 characters. `*words*` render teal. (Do not use `_` here: it is headline markup.) |
| `by` | Who said it, up to 40 characters, shown as `— by`. |
| `quoteAt`, `byAt` | Beats: the quote starts revealing, the attribution appears. |
| `label` | Optional small caps tag above the quote, up to 24 characters. |

```json
{"id": "quote", "type": "quote", "label": "Feedback",
 "quote": "You built an app at 3 a.m. while she slept on your chest? That is the *most dad thing* ever.",
 "captions": ["You built an app at 3 a.m.", "while she slept on your chest?", "That is the most dad thing ever.", "Mom, after the changelog."],
 "quoteAt": "c0", "by": "Mom, after the changelog", "byAt": "c3"}
```

#### `compare`: two cards side by side with a VS badge

| Field | Meaning |
| --- | --- |
| `headline` | Headline. |
| `left`, `right` | `{"title": up to 14 chars, "items": 1 to 4 strings of up to 30 chars, "at": beat}`. Left is muted with crosses (the "before"), right is teal with ticks. The items of a card reveal one after another once the card appears. |
| `vsAt` | Optional beat for the VS badge. Default: when the right card appears. |

```json
{"id": "compare", "type": "compare", "headline": "Guessing vs *logging*",
 "captions": ["Before, it was guesswork.", "Notes and group chats.", "Now it is one tap."],
 "left": {"title": "Before", "at": "c1", "items": ["Notes on the fridge", "Did you feed her yet?"]},
 "right": {"title": "Tiny Toes", "at": "c2", "items": ["One tap, logged", "Synced for both of us"]}}
```

#### `stat`: one big number over a label

| Field | Meaning |
| --- | --- |
| `headline` | Headline. |
| `value` | A number counts up from 0 to it (decimals kept, `99.5` counts to `99.5`), or short text such as `"2:58"` pops in. Up to 8 characters. |
| `prefix`, `suffix` | Optional, up to 4 characters each, drawn smaller in serif italic (`"%"`, `"a.m."`, `"$"`). |
| `label` | What the number is, up to 40 characters. |
| `valueAt`, `labelAt` | Beats: the number starts, the label appears. |

```json
{"id": "stat", "type": "stat", "headline": "Night shifts, *tracked*", "value": 99.5, "suffix": "%",
 "label": "of 3 a.m. feedings logged one-handed", "captions": ["Last month,", "nearly every night feeding", "got logged one-handed."],
 "valueAt": "c1", "labelAt": "c2"}
```

#### `code`: an editor window that types itself

| Field | Meaning |
| --- | --- |
| `headline` | Headline. |
| `file` | Optional file name in the title bar (24 characters). |
| `lines` | 2 to 9 lines of code, 38 characters each; `""` is a blank line. Comments, strings, keywords, numbers and object keys are coloured. |
| `linesAt` | Beat: the first line starts typing; the rest follow one after another. |
| `highlights` | Optional, up to 3: `[{"line": 0, "at": "c2"}]` lights up a line (0 = first). |

```json
{"id": "dev", "type": "code", "headline": "Rules as *config*", "file": "milk-rules.ts",
 "captions": ["Dev lesson:", "the rules live in config,", "and history is append-only."],
 "lines": ["const MILK_RULES = {", "  fresh: { room: '4h', fridge: '4d' },", "  thawed: { fridge: '24h' },", "};", "",
           "events.push({ status: 'expired' });"],
 "linesAt": "c0+0.3", "highlights": [{"line": 1, "at": "c1"}, {"line": 5, "at": "c2"}]}
```

#### `steps`: numbered dots joined by a rail that draws itself

| Field | Meaning |
| --- | --- |
| `headline` | Headline. |
| `steps` | 2 to 5 of `{"text", "sub", "at"}`: `text` up to 26 characters, optional `sub` up to 36. When a step arrives, the rail draws down to it and the step before fills in. |

```json
{"id": "flow", "type": "steps", "headline": "Every bottle, a _timeline_",
 "captions": ["Pumped,", "into the fridge,", "warmed,", "then the clock runs."],
 "steps": [{"text": "Pumped", "sub": "2:10 pm", "at": "c0"}, {"text": "Fridge", "sub": "4 days left", "at": "c1"},
           {"text": "Warmed", "sub": "2 hours left", "at": "c2"}, {"text": "Expired", "sub": "goes to bath time", "at": "c3"}]}
```

#### `chart`: bars that grow to their values

| Field | Meaning |
| --- | --- |
| `headline` | Headline. |
| `bars` | 2 to 5 of `{"label", "value", "at"}`: `label` up to 10 characters, `value` a number (heights are relative to the largest). |
| `prefix`, `suffix` | Optional, up to 4 characters each, around every value. |
| `highlight` | Optional bar index drawn in teal. |

```json
{"id": "sleep", "type": "chart", "headline": "Sleep, _week one_", "suffix": "h",
 "captions": ["Monday, four hours.", "Wednesday, three.", "Saturday? Six. A miracle."],
 "bars": [{"label": "Mon", "value": 4, "at": "c0"}, {"label": "Wed", "value": 3, "at": "c1"}, {"label": "Sat", "value": 6, "at": "c2"}],
 "highlight": 2}
```

### AI Dad Hacks must really work

Every hack in the series has to work for a viewer who copies it, today, exactly as the video shows. Before an episode
is written (by a person or by the scheduled run):

1. **Research it in the official docs** (claude.com, code.claude.com, support.claude.com, docs.claude.com, the
   vendor's own docs for any connector, help.openai.com or openai.com for a ChatGPT claim). Blogs can point the way but
   never settle a claim. Prefer a hack that needs no setup; when it needs one (a connector, Claude Code, a plan),
   the video and the caption say so.
2. **Write down every claim** the video makes about what the AI can do, and only claim what the docs support. Say
   where it works (Claude app, Claude Code, which connector, which plan or product edition) and give the exact setup
   in the caption.
3. **Have it reviewed separately**: a fresh agent (or Kindred) that did not write the episode re-checks every claim
   against the sources and applies or lists fixes. Record the result.

`build.py` refuses an `"adh"` episode without this, before any voice is paid for:

```json
"verified": {
  "checked": "2026-12-06",
  "worksIn": "Claude Code (in the project folder) + Atlassian MCP server, Jira Cloud",
  "sources": [{"title": "Atlassian: Getting started with the Rovo MCP Server", "url": "https://support.atlassian.com/..."}],
  "claims": ["Claude Code reads your Jira Cloud tickets once the Atlassian MCP server is added"],
  "review": {"by": "subagent", "on": "2026-12-06", "result": "All claims true; fix applied: say Jira Cloud"}
}
```

`review.by` is `"subagent"` or `"kindred"`; a result that starts with "pending" fails the build. Recheck the sources when
an episode is rebuilt more than a month after `checked`: products change.

### AI Dad Hacks rules (`"series": "adh"`)

- The narration names **Claude**: Claude alone, or Claude and ChatGPT when the hack works in both. `build.py`
  refuses an AI Dad Hacks episode whose captions never say "Claude".
- Clawd, the hand-painted Claude Code character, appears in every scene as a character clip from the act library in
  `clawd/acts/` (no background; see [`clawd/README.md`](clawd/README.md)).
  Tiny Toes episodes don't use Clawd.
- ChatGPT is named in words only (narration, captions, a `chat` window title). We don't draw, copy or animate the
  ChatGPT logo or any other brand mark, and nothing may suggest a sponsorship.
- Health topics end on "check with your pedia".
- The `caption` is short: one or two sentences of story and where it works, then a `Prompt:` line with the exact
  prompt in quotes on the next line, then the hashtag. Setup and safety detail stays on screen (or in a pinned
  comment), not in the caption. `build.py` refuses an `"adh"` caption without the `Prompt:` block or with a story
  part over 280 characters.

  ```
  Zero sleep, half-empty ref, newborn at home. I snapped the fridge, added the rest by voice, and Claude planned our whole day of meals. Works in Claude or ChatGPT.

  Prompt:
  "Plan our meals for the whole day: breakfast, lunch, merienda, dinner. ..."

  #devdaddiaryph
  ```

#### ChatGPT-feature episodes (opt-in, per episode)

A one-off AI Dad Hacks episode about a ChatGPT feature may opt out of two series rules. Every episode without these
keys keeps the rules above (names Claude, Clawd acts, no third-party logo).

```json
"aiTool": "chatgpt",
"mascot": "none",
"extLogo": {"file": "assets/ext/chatgpt-logo.png", "scene": "talk", "motion": "bounce-float"}
```

`build.py` (`check_ai_tool`, `lint_ext_logo`) enforces:
- `"mascot": "none"` only with `"aiTool": "chatgpt"`; then no scene may play a Clawd clip (`clawd/acts/`, no mixing).
  The episode brings its own original guide character instead.
- `extLogo` only with `"aiTool": "chatgpt"`, in exactly one scene, on plain dotted paper (no `bg` on that scene).
  The file is the official ChatGPT logo from openai.com/brand at `template/assets/ext/chatgpt-logo.png`, used as is.
- `extLogo.motion` is `none`, `fade` or `bounce-float` (drops in 120 px with two decaying bounces in ~0.5 s, scale
  0.9 → 1, then bobs ±6 px on a 1.2 s sine; a `boing` on the landing).
- The logo is one untouched image layer (`.xlogo`, drawn between `// xlogo:begin` and `// xlogo:end` in
  `template/index.html`): only translateY, opacity and uniform scale. No rotate, skew, squash or stretch, filters,
  blend modes, recolor, masks, crops or doodle strokes, and nothing else in the template may touch it. It renders no
  taller than the Dev Dad Diary header logo.
- The caption contains `Not sponsored. ChatGPT is a trademark of OpenAI.`
- The narration names ChatGPT at least once (instead of Claude). Fresh components, the caption shape and the
  separate review still apply.

#### `title`: a small tag and big lines that rise in

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 5 lines, up to 16 characters each; `*teal*` and `_coral_` markup. |
| `tag` | Optional small label above, up to 24 characters (default: the series label and number). |

```json
{"id": "hook", "type": "title", "hold": 3.6, "tag": "AI DAD HACK #1",
 "lines": ["My toddler", "is the _hero_", "of tonight's", "story."],
 "captions": ["Bedtime story na naman."]}
```

#### `counter`: a number that counts up, a shout and a draining meter

| Field | Meaning |
| --- | --- |
| `label` | Small label over the number, up to 26 characters. |
| `value` | The number it counts up to. |
| `clock` | Optional running clock under it: `{"from": "8:47 PM", "minutes": 45}`. |
| `bubble` | Optional shout that pops in under the card, up to 22 characters. |
| `meter` | Optional label of a bar that drains (up to 24 characters). |

```json
{"id": "count", "type": "counter", "hold": 4.8, "label": "BEDTIME STORIES TOLD", "value": 347,
 "clock": {"from": "8:47 PM", "minutes": 45}, "bubble": "Isa pa, Papa!", "meter": "DAD'S IMAGINATION",
 "captions": ["Story number three hundred something."]}
```

#### `storybook`: a story page whose lines come in one by one

| Field | Meaning |
| --- | --- |
| `title` | 1 or 2 lines, up to 22 characters each. |
| `lines` | 1 to 5 lines, up to 62 characters each; `_word_` is bold coral. |
| `chapter` | Optional small tag, up to 20 characters. |
| `art` | Optional doodle that draws itself: `"dino"`, or `"note"` (a sticky note with a teal check, for notes, lists and standups). |

```json
{"id": "story", "type": "storybook", "hold": 7.8, "chapter": "CHAPTER 1", "title": ["Mika & the Dino", "Who Lost His Roar"],
 "art": "dino", "lines": ["Every night, Dino roared his biggest ROAR…", "until one day, his teeth felt _sticky_."],
 "captions": ["Two minutes later, a story where she is the hero."]}
```

#### `payoff`: one huge number with its unit

| Field | Meaning |
| --- | --- |
| `label` | Small label above, up to 22 characters. |
| `value` | The number it counts up to (up to 4 characters). |
| `unit` | Optional, up to 6 characters, after the number. |
| `note` | Optional line that pops in below, up to 28 characters. |
| `art` | Optional picture above: `"moon"` (the sleepy moon, for sleep topics) or `"coffee"` (a mug with rising steam, for mornings and work). |

```json
{"id": "payoff", "type": "payoff", "hold": 4, "label": "TULOG IN", "value": 6, "unit": "min",
 "note": "+ toothbrush tomorrow ✓", "art": "moon", "captions": ["Tulog in six minutes."]}
```

#### `outro`: call-to-action cards, then the logo draws itself

| Field | Meaning |
| --- | --- |
| `cards` | 1 or 2 of `{"tag", "text"}`: tag up to 16 characters, text up to 56. The first card is teal, the second white. |
| `handle` | Optional, under the logo (default `@devdaddiaryph`). |

```json
{"id": "cta", "type": "outro", "hold": 4.6,
 "cards": [{"tag": "SAVE THIS", "text": "Prompt is in the description 📌"}, {"tag": "YOUR TURN", "text": "Comment your kid's favorite toy."}],
 "captions": ["Save the prompt."]}
```

#### `chat`: an AI chat window, typed prompt, then the reply

The core scene of AI Dad Hacks. The window header is generic (no AI brand logos); name the tool in the narration if you like.

| Field | Meaning |
| --- | --- |
| `headline` | Optional. Without it the window sits higher and taller, as in the AI Dad Hack #1 sample. |
| `app` | Optional window title, up to 20 characters (default `my-ai-chat`). |
| `prompt` | 1 to 7 lines, up to 34 characters each, typed in one after another (an empty string is a blank line). |
| `promptAt` | When typing starts. Typing is squeezed so the prompt finishes before `replyAt`. |
| `reply` | Optional 1 to 5 lines, up to 34 characters each, that come in one by one after Send is pressed. |
| `replyAt` | When the reply starts (needed with `reply`). |

```json
{"id": "prompt", "type": "chat", "headline": "So I asked the _AI_",
 "captions": ["So I gave it her favorite toy,", "what happened today,", "and one lesson.", "Two minutes later:"],
 "prompt": ["Write a 2-min bedtime story.", "Hero: Mika + her toy Dino.", "Today: she refused to brush.", "Lesson: brushing = superpower."],
 "promptAt": "c0", "reply": ["Mika & the Dino", "Who Lost His Roar ✨"], "replyAt": "c3"}
```

### Dad Lessons rules (`"series": "dl"`)

Researched baby explainers: one baby thing per episode (lungad vs suka, hiccups, poop colors...), told by a dad who
looked it up, never by a doctor. Folders `ep201` onward; title `Dad Lesson #N: <hook>`; pill `DAD LESSON #NN`.

- **Look:** the doodle look (same dotted paper, cards, fonts, captions, safe zone), a **coral** pill (`#e2735a`) with
  the number in ink, **no Clawd**, and a footer on every frame: "Batay sa research · Hindi kapalit ng payo ng pedia".
- **Sources:** every claim rests on official health bodies (AAP HealthyChildren.org, NIH: NIDDK and MedlinePlus, CDC,
  WHO, NHS, DOH, PPS) with children's hospital pages (Seattle Children's, Mayo Clinic, Cleveland Clinic) as
  cross-checks. Reddit and parenting forums pick the topic (what parents keep asking); they never back a claim, and
  neither do blogs or brands. `build.py` refuses a `verified.sources` URL outside `HEALTH_HOSTS`. When two sources
  differ, the episode says the more cautious one.
- **Review:** the same `"verified"` block as AI Dad Hacks, minus `worksIn`, plus `"pediaReview"`: who reviewed it as a
  pedia, or `"none (light-delivery disclaimer rule applies)"`. Never imply a medical review that didn't happen.
- **Light delivery:** reassuring, not defensive. The narration says it once ("Dad research lang 'to, hindi kapalit ng
  pedia") and `build.py` checks the narration mentions the pedia. Red flags stay direct ("pedia agad"). The sources
  scene shows "Hindi hula. Research 'to." with a numbered references card; the ending card says "Para sigurado, si
  pedia pa rin ang best na kausap."
- **Caption:** one or two warm lines that send parents to their pedia, then the source links (https). `build.py`
  checks both.
- **Never:** medicines or doses, fever numbers, treatments, diagnosing, fear-bait hooks, next-episode teases.
- Fresh components apply as for AI Dad Hacks: a scene type used by any AI Dad Hacks or Dad Lessons episode is off
  limits to the others (`outro` is shared).

### Fresh components (AI Dad Hacks)

Tiny Toes (from EP 03) aims for fresh components too: `build.py` warns (doesn't fail) when a Tiny Toes episode reuses a scene type from another Tiny Toes episode. Make new ones where possible.

Every AI Dad Hacks episode gets its **own** scene types and illustrations, so no two episodes look alike.
`build.py` refuses an `"adh"` episode that uses a scene type another `"adh"` episode already uses. Only the `outro`
(the brand lockup), props (visual continuity) and Clawd clips are shared. Tiny Toes episodes are not affected.

A new AI Dad Hacks episode therefore comes with new components: a check in `scenes.py` (add it to `SCENE_TYPES`,
`REQUIRED`, `LIMITS`, `CHECKS`), its drawing in `template/index.html` (CSS plus a `BUILD.<type>`), a section and a
`{"id": ...}` example here, its `motions.SOUND_MOTIONS` entry (see Sound effects), and the type added to `SELF_PACED`
in `build.py` if it paces itself. Give the new CSS
classes the component's own prefix (`.bt-c .slp`, not `.bt-c .sl`): many top-level classes start at `opacity: 0` and
wait for their own animation, so borrowing one hides the text for good (ep101's "3h sleep" labels never showed).
`tests/test_build.py` fails on a scoped rule that reuses a hidden top-level class. Who owns what so far:

| Episode | Scene types |
| --- | --- |
| ep101 (#1, whole-day meals) | `fridge`, `battery`, `photochat`, `mealboard`, `receipt` |
| unused, free for a new episode | `toolrun`, `nightlog`, `call` |
| ep102 (#2, bedtime story) | `title`, `counter`, `chat`, `storybook`, `payoff` |
| ep103 (#3, baby budget) | `lockscreen`, `voicenote`, `budgetbar`, `stickies` |
| ep104 (#4, night-before bag check) | `povcard`, `bagspread`, `snapask`, `packcheck`, `nightmorning` |
| ep105 (#5, two-parent to-do split) | `seesaw`, `taskpile`, `voicecup`, `dutyboard`, `sendshot` |
| ep106 (#6, one-month letter) | `memjar`, `monthcal`, `nightmic`, `letterfold` |
| ep107 (#7, one-handed standup) | `onehand`, `armmic`, `standup3`, `callread` |
| ep108 (#8, page photo → explain + quiz) | `pagestuck`, `cribside`, `explain3`, `quizcard` |
| ep109 (#9, grocery list by store section) | `aislewin`, `listscraps`, `doormic`, `aislesort` |
| ep110 (#10, night-shift split) | `shiftq`, `bothup`, `couchmic`, `shiftbar` |
| ep111 (#11, Remote Control from the waiting room) | `phonepeek`, `qrbeam`, `approvetap`, `laptopawake` |
| ep112 (#12, price per piece before the 12.12 sale) | `packmyth`, `cartnight`, `shotpick`, `unitrank` |
| ep113 (#13, Claude Duet messages first) | `nightfeed`, `watchloop`, `firstping`, `okfirst` |
| ep114 (#14, cloud session with the laptop shut) | `lidshut`, `repopick`, `strollerwalk`, `branchcard` |
| ep115 (#15, a one-page sheet for Lola) | `fridgenote`, `lolabuzz`, `walkmic`, `sitsheet` |
| ep116 (#16, ElevenLabs voices Claude's script) | `whovoice`, `napdesk`, `connplug`, `scriptvoice`, `hopcut` |
| ep117 (#17, newborn paperwork checklist) | `deskpile`, `micplan`, `searchtabs`, `datetrail`, `qflip` |
| ep118 (#18, Spotify connector focus playlist) | `vibelist`, `shnscroll`, `cablelink`, `vibeprompt`, `finetags` |
| ep119 (#19, Todoist connector: tomorrow's tasks, assigned) | `twominds`, `twosetup`, `nightsend`, `assignlist`, `nightcheck` |
| ep120 (#20, Canva connector: monthsary card) | `mcardq`, `linkonce`, `brewsend`, `optpick`, `exportduo` |
| ep121 (#21, baby book PDF from an interview) | `printpage`, `capswitch`, `bookprompt`, `qaloop`, `pdfdrop` |
| ep122 (#22, Excel baby-expense tracker from receipt photos) | `rcptfan`, `snapstack`, `sheetask`, `cellgrid`, `weekloop` |
| ep123 (#23, Claude Home Screen widget: bills board) | `billq`, `billprompt`, `boardbuild`, `pinhome`, `wgtcatch` |
| ep124 (#24, ChatGPT Skydive; a ChatGPT-feature episode, no Clawd) | `soloclick`, `talkwave`, `sheetsnap`, `calslide`, `circlehint`, `holdup`, `usagejar` (+ the optional `guide` on any scene) |
| ep125 (#25, Notion connector: a shared family page) | `askloop`, `nlinkset`, `famprompt`, `pagebuild`, `shareedit` |
| ep126 (#26, voice mode as a ten-minute tutor) | `learnq`, `waveicon`, `tutorsay`, `hushmode`, `recapflip` |
| ep127 (#27, one WFH day on three Claude tools) | `grabhand`, `dayclock`, `lidrule`, `planbadge`, `reviewgate` |
| ep128 (#28, Claude memory: kitchen rules once, tomorrow's ulam every night) | `retypestack`, `remembernote`, `nightask`, `memtopics`, `memoff` |
| ep129 (#29, Claude dictation in Tagalog: tomorrow's errands, one list for two) | `tlclaim`, `langpick`, `kyramic`, `hatilist`, `micwave` |
| ep130 (#30, Claude Docs: the family's Christmas messages, one doc with a tab each) | `tabdoc`, `gcflood`, `docprompt`, `tabfill`, `linkshare` |
| ep131 (#31, quick write in the Claude desktop app: hold a key, talk, the client reply lands) | `qwcold`, `qwswitch`, `qwkeyhold`, `qwspeak`, `qwrules` |
| ep132 (#32, Claude on CarPlay: the client concern talked through in traffic, a doc, the grocery list) | `cpjam`, `cpdash`, `cpask`, `cpdoc`, `cppark` |
| ep133 (#33, "Scam ba 'to?": screenshot the parcel text, ask Claude for the red flags) | `scamq`, `shotguard`, `redask`, `flagpins`, `antiscam` |
| ep134 (#34, the 9 PM client contract: one PDF, a summary with page numbers) | `ctrfirst`, `pdfpick`, `clauseask`, `pagecite`, `askclient` |
| ep135 (#35, palengke run: voice mode as a hands-free checklist) | `plkq`, `plkwave`, `plkplan`, `plkstall`, `plkleft` |
| ep136 (#36, client work at night: Gmail connector, Engineering plugin, Word skill) | `kpq`, `kpconn`, `kpplug`, `kpslash`, `kpdocx` |
| ep137 (#37, a Claude Project as a nightly study shelf: files + instructions once, one line a night) | `pjq`, `pjshelf`, `pjrules`, `pjnight`, `pjcarry` |
| ep138 (#38, Christmas leftovers: one photo + web search → a 3-day menu with official sources, USDA rules) | `tiraq`, `tirasnap`, `tiraask`, `tiramenu`, `tirarules` |
| ep139 (#39, night shift set up from one chat: the Claude app sets the alarm, the calendar event and the message draft through the phone's own apps) | `phxq`, `phxapps`, `phxalarm`, `phxcards`, `phxtips` |
| ep140 (#40, January baby budget in Claude Sheets: one prompt makes a sheet with formulas, red if over and a pie chart; one line a night updates it) | `bshq`, `bshask`, `bshgrid`, `bshnight`, `bshtips` |
| ep141 (#41, post-Christmas house reset on a Claude whiteboard: a dictated brain dump becomes groups and arrows, then a timeline, and Claude finds the missing step) | `wbdq`, `wbdask`, `wbdsort`, `wbdtime`, `wbdtips` |
| ep142 (#42, back-to-work Monday: the Google Calendar connector splits Kyra duty around both parents' meetings, plan first, then the events with misis as guest) | `gcdq`, `gcdlink`, `gcdask`, `gcdadd`, `gcdtips` |
| ep143 (#43, Lola's stories for Kyra: voice mode in Tagalog interviews Lola, then a Claude Doc with a tab per story) | `lskq`, `lskset`, `lsktalk`, `lskdoc`, `lsktips` |
| ep144 (#44, year-end client inbox: the Gmail connector finds unreplied client emails, replies sent only after Allow once) | `inbq`, `inblink`, `inbask`, `inbsend`, `inbtips` |
| ep145 (#45, a free night class: the Claude Academy plugin teaches one lesson a part at a time in the Claude app) | `acdq`, `acdadd`, `acdask`, `acdstep`, `acdtips` |
| ep146 (#46, "Ano'ng ulam bukas?": Claude makes a small ref-check ulam tool as an artifact on claude.ai, Free plan) | `ulmq`, `ulmset`, `ulmask`, `ulmtool`, `ulmtips` |
| (unused: ep117's held first draft, calm the 11 PM text) | `hotdraft`, `sinkstack`, `pastecalm`, `tonedial` |
| ep201 (Dad Lesson #1, lungad vs suka) | `askcard`, `shirtspot`, `splitflow`, `facegrid`, `flagstack`, `refcard`, `pediacard` |
| ep202 (Dad Lesson #2, colic) | `checkcry`, `duskroom`, `ruleof3`, `cuebaby`, `monthpath`, `soothekit`, `breakcard`, `alertladder`, `shelfrefs`, `heartnote` |
| ep203 (Dad Lesson #3, light-show videos) | `swirlhook`, `feedscroll`, `agegate`, `swapcards`, `lolacall`, `pinboard`, `stethnote` |
| ep204 (Dad Lesson #4, hiccups) | `hichook`, `threadhead`, `normalnote`, `feedpause`, `sourcescan`, `flagsplit`, `refclip`, `armscard` |
| ep205 (Dad Lesson #5, burping) | `pathook`, `airbelly`, `burphold`, `burpclock`, `bikelegs`, `pediaalarm`, `tickrefs`, `wavebye` |
| ep206 (Dad Lesson #6, startle reflex) | `startlepov`, `nightsearch`, `moroname`, `triggertiles`, `fadecurve`, `swaddlecheck`, `stoplight`, `stamprefs`, `nightlight` |
| ep207 (Dad Lesson #7, tummy time) | `minutedial`, `matcry`, `musclemap`, `tummyclock`, `trickgrid`, `awakerule`, `headcheck`, `matrefs`, `chesthug` |
| ep208 (Dad Lesson #8, bungang-araw) | `powdermyth`, `balotbaby`, `sweatpore`, `rashmap`, `coolkit`, `skipshelf`, `rashtiers`, `sampayrefs`, `breezecard` |
| ep209 (Dad Lesson #9, baby poop colors) | `diaperpeek`, `changemat`, `daystrip`, `milkpair`, `swatchfan`, `alarmswatch`, `wipesrefs`, `cleancard` |
| ep210 (Dad Lesson #10, umbilical cord care) | `stumphook`, `cordworry`, `airfold`, `spongebath`, `stumpdays`, `navelalarm`, `kitrefs`, `navelcard` |
| ep211 (Dad Lesson #11, teething myths) | `toothmyth`, `droolbib`, `toothtime`, `nocause`, `gumsigns`, `coolring`, `toothalarm`, `toothrefs`, `smilecard` |
| ep212 (Dad Lesson #12, water before six months) | `zerodrop`, `lolacup`, `milkfill`, `eggtummy`, `scoopcheck`, `sunswitch`, `cupday`, `wetalarm`, `jugrefs`, `bottlecard` |
| ep213 (Dad Lesson #13, crossed eyes / duling) | `eyeq`, `crossnap`, `eyelearn`, `foldpeek`, `whycheck`, `eyealarm`, `eyerefs`, `peekcard` |
| ep214 (Dad Lesson #14, bunbunan / soft spot) | `spotq`, `chestnap`, `skullmap`, `pulsefeel`, `spotclose`, `domealarm`, `bonnetrefs`, `palmcard` |
| ep215 (Dad Lesson #15, hinga ni baby / newborn breathing) | `breathq`, `cribwatch`, `pausewave`, `noisecheck`, `calmcheck`, `lungalarm`, `mobilerefs`, `breathcard` |
| ep216 (Dad Lesson #16, flat head / unan na may butas) | `flatq`, `crownpat`, `platemap`, `pillowx`, `turnweek`, `tiltflag`, `quiltrefs`, `cuddlecard` |
| ep217 (Dad Lesson #17, Myth or fact? masasanay sa karga) | `sabinila`, `downup`, `crymeter`, `bigverdict`, `cribbreak`, `crytalk`, `verdictrefs`, `lolahug` |
| ep218 (Dad Lesson #18, Myth or fact? sipon 'pag tag-ulan) | `ulanq`, `rainpane`, `dropscope`, `splashstamp`, `sinksuds`, `umbreltier`, `puddlerefs`, `payongcard` |
| ep219 (Dad Lesson #19, butlig sa mukha: milia vs baby acne) | `bumpcount`, `mirrorpeek`, `twinbumps`, `bumpclock`, `dodont`, `skinladder`, `soaprefs`, `kisscard` |
| ep220 (Dad Lesson #20, cradle cap / parang balakubak) | `flakepov`, `towelhair`, `capnamed`, `softbrush`, `nopickx`, `hairgrow`, `capflags`, `combrefs`, `brushcard` |
| ep221 (Dad Lesson #21, Myth or fact? andador para maglakad) | `andq`, `walkwhy`, `walkcheck`, `walkhazard`, `walkstamp`, `walkswap`, `walktier`, `wheelrefs`, `walkcard` |
| ep222 (Dad Lesson #22, newborn jaundice / paninilaw) | `tintq`, `lolawindow`, `bilidown`, `lightlook`, `sunnope`, `feedclock`, `tintflags`, `lamprefs`, `glowcard` |
| ep223 (Dad Lesson #23, blocked tear duct / luha at muta) | `tearq`, `mutamorn`, `ductmap`, `cottonsteps`, `swabmaybe`, `ductyear`, `eyetiers`, `tissuerefs`, `eyecard` |
| ep224 (Dad Lesson #24, Myth or fact? bigkis para sa pusod) | `bigkisq`, `pusodwhy`, `holecheck`, `closeyears`, `bandstamp`, `letbe`, `bulgetier`, `sashrefs`, `pusodcard` |
| ep225 (Dad Lesson #25, kuko ni baby / trimming baby's nails) | `kukoq`, `kukonap`, `wavehand`, `trimtools`, `naptrim`, `tippress`, `nailcal`, `nailtiers`, `clipperrefs`, `kukocard` |
| ep226 (Dad Lesson #26, padapa o tihaya / safe sleep position) | `tihayaq`, `cribnight`, `posecards`, `pipeslide`, `barecrib`, `roomnear`, `rollboth`, `sleeptiers`, `moonrefs`, `tihayacard` |
| ep227 (Dad Lesson #27, Myth or fact? dalawang language kay baby) | `wikaq`, `wikawhy`, `wikacheck`, `wikawords`, `wikastamp`, `wikatalk`, `wikatier`, `wikarefs`, `wikacard` |
| ep228 (Dad Lesson #28, tsupon / pacifier rules) | `tsupq`, `tsupcry`, `tsupwhen`, `tsupnap`, `tsupfeed`, `honeyx`, `tsupsafe`, `tsuptiers`, `tsuprefs`, `tsupcard` |
| ep229 (Dad Lesson #29, paligo / how often and how to bathe a baby) | `paligoq`, `pawisdad`, `tubweek`, `toptail`, `elbowdip`, `handstay`, `tubtiers`, `bubblerefs`, `towelcard` |
| ep231 (Dad Lesson #31, puti sa dila / milk tongue vs oral thrush) | `dilaq`, `dilapov`, `dilavs`, `dilawipe`, `dilawhy`, `dilamom`, `dilatiers`, `dilarefs`, `dilacard` |
| ep232 (Dad Lesson #32, sapat ba ang dede / is baby getting enough milk) | `sapatq`, `sapatpov`, `sapatcue`, `sapatfeed`, `sapatdiaper`, `sapatweigh`, `sapattiers`, `sapatrefs`, `sapatcard` |
| ep254 (Dad Lesson #54, Myth or fact? huwag munang bigyan ng itlog at mani) | `algq`, `algwhy`, `algcheck`, `algday`, `algstamp`, `algdo`, `algtier`, `algrefs`, `algcard` |
| ep251 (Dad Lesson #51, Myth or fact? huwag ilabas si baby sa tanghaling tapat) | `tgtq`, `tgtwhy`, `tgtcheck`, `tgthours`, `tgtstamp`, `tgtdo`, `tgttier`, `tgtrefs`, `tgtcard` |
| ep248 (Dad Lesson #48, Myth or fact? ilang araw nang hindi dumudumi si baby, tibi na 'yan) | `tbiq`, `tbiwhy`, `tbicheck`, `tbivs`, `tbistamp`, `tbido`, `tbitier`, `tbirefs`, `tbicard` |
| ep245 (Dad Lesson #45, Myth or fact? malamig ang kamay ni baby, nilalamig siya) | `lmgq`, `lmgwhy`, `lmgcheck`, `lmgfeel`, `lmgstamp`, `lmgdo`, `lmgtier`, `lmgrefs`, `lmgcard` |
| ep242 (Dad Lesson #42, Myth or fact? huwag patayuin si baby, magiging sakang) | `skgq`, `skgwhy`, `skgcheck`, `skgage`, `skgstamp`, `skgdo`, `skgtier`, `skgrefs`, `skgcard` |
| ep246 (Dad Lesson #46, car seat rules / kandong lang sa taxi?) | `kstq`, `kstpov`, `kstarms`, `kstrear`, `kstfit`, `kstride`, `ksttier`, `kstrefs`, `kstcard` |
| ep255 (Dad Lesson #55, bedtime routine and drowsy-not-asleep / nilapag, gising agad) | `heleq`, `helepov`, `helenorm`, `helesteps`, `helesame`, `heledrowsy`, `helesafe`, `heletier`, `helerefs`, `helecard` |
| ep253 (Dad Lesson #53, mouthing and small objects / lahat sinusubo ni baby) | `subq`, `subpov`, `subwhy`, `subbawal`, `subrules`, `subbatt`, `subtier`, `subrefs`, `subcard` |
| ep252 (Dad Lesson #52, gagging vs choking / naduduwal o nabubulunan) | `blnq`, `blnpov`, `blnvs`, `blnwhy`, `blnseat`, `blncut`, `blnready`, `blntier`, `blnrefs`, `blncard` |
| ep250 (Dad Lesson #50, brushing baby's first teeth / unang ngipin) | `ngpq`, `ngppov`, `ngpgum`, `ngpstart`, `ngpsmear`, `ngpday`, `ngpbote`, `ngptier`, `ngprefs`, `ngpcard` |
| ep249 (Dad Lesson #49, asleep in a duyan, swing or car seat / ilipat ba?) | `duaq`, `duapov`, `duawhy`, `duaflat`, `duanot`, `duamove`, `duatier`, `duarefs`, `duacard` |
| ep247 (Dad Lesson #47, falls from the bed / nahulog sa kama) | `hlgq`, `hlgpov`, `hlgwhy`, `hlgnever`, `hlgdo`, `hlgafter`, `hlgtier`, `hlgrefs`, `hlgcard` |
| ep244 (Dad Lesson #44, diaper rash / namumula ang pwet) | `dprq`, `dprpov`, `dprwhy`, `dprsteps`, `dprskip`, `dprtier`, `dprrefs`, `dprcard` |
| ep243 (Dad Lesson #43, starting solids / signs of readiness) | `sldq`, `sldpov`, `sldage`, `sldsigns`, `sldvs`, `sldfirst`, `sldtier`, `sldrefs`, `sldcard` |
| ep241 (Dad Lesson #41, birthmarks / Mongolian spot o pasa) | `balq`, `balpov`, `balname`, `balvs`, `balyear`, `balother`, `baltier`, `balrefs`, `balcard` |
| ep240 (Dad Lesson #40, cluster feeding / dede nang dede) | `cluq`, `clupov`, `cluwhat`, `clumilk`, `clusign`, `cluhelp`, `clutier`, `clurefs`, `clucard` |
| ep238 (Dad Lesson #38, first smile / unang ngiti) | `ngitiq`, `ngitipov`, `ngititwo`, `ngitiplay`, `ngiticheck`, `ngitikorek`, `ngititier`, `ngitirefs`, `ngiticard` |
| ep237 (Dad Lesson #37, straining vs constipation / umiiri si baby) | `iriq`, `iripov`, `iriwhy`, `iritest`, `iriweek`, `irihelp`, `iritier`, `irirefs`, `iricard` |
| ep239 (Dad Lesson #39, Myth or fact? bawal magpadede 'pag may sakit si Mommy) | `sakq`, `sakwhy`, `sakcheck`, `sakshield`, `sakstamp`, `sakdo`, `saktier`, `sakrefs`, `sakcard` |
| ep236 (Dad Lesson #36, Myth or fact? dede sa bote nang nakahiga) | `tngq`, `tngwhy`, `tngcheck`, `tngrisk`, `tngstamp`, `tnghold`, `tngtier`, `tngrefs`, `tngcard` |
| ep233 (Dad Lesson #33, Myth or fact? cereal sa dede para mahimbing) | `cerq`, `cerwhy`, `cercheck`, `cerrisk`, `cerstamp`, `cerdo`, `certier`, `cerrefs`, `cercard` |
| ep234 (Dad Lesson #34, separation anxiety / umiiyak 'pag umaalis ka) | `layoq`, `layopov`, `layoage`, `layowhy`, `layopeek`, `layobye`, `layotier`, `layorefs`, `layocard` |
| ep235 (Dad Lesson #35, day-night reversal / baliktad ang tulog) | `puyatq`, `puyatpov`, `puyatwomb`, `puyatsun`, `puyatmoon`, `puyatnap`, `puyatweeks`, `puyattier`, `puyatrefs`, `puyatcard` |
| ep230 (Dad Lesson #30, Myth or fact? bawal halikan si baby) | `halikq`, `halikwhy`, `halikcheck`, `halikheal`, `halikstamp`, `halikdo`, `haliktier`, `halikrefs`, `halikcard` |
| ep05 (Tiny Toes #5, family sync) | `triblame`, `tapgrid`, `triphone` |

Every item below takes an optional `at` beat; without one the items spread across the scene.

#### `lockscreen`: a phone lock screen, notifications drop in and it buzzes

| Field | Meaning |
| --- | --- |
| `time` | Big clock, up to 5 characters (`"8:55"`). |
| `date` | Optional line under it, up to 20 characters. |
| `notes` | 1 to 4 of `{"app": up to 14, "text": up to 30, "alert": true for coral, "at"}`. |

```json
{"id": "hook", "type": "lockscreen", "time": "8:55", "date": "MONDAY",
 "notes": [{"app": "CALENDAR", "text": "Standup in 5 min"}, {"app": "BRAIN", "text": "404: yesterday not found", "alert": true}],
 "captions": ["Eight fifty-five.", "Standup in five minutes."]}
```

#### `nightlog`: a night-sky card, bottles drop on a moon-to-sun timeline, a count, a stamp

| Field | Meaning |
| --- | --- |
| `label` | Small label top left, up to 22 characters. |
| `from`, `to` | Ends of the timeline, hours like `"12 AM"` and `"6 AM"`. |
| `marks` | 1 to 6 of `{"time": "2:10", "at"}`: a bottle drops at that spot and the count goes up. |
| `stamp`, `stampAt` | Optional rubber stamp (up to 20 characters) that slams in under the card. |

```json
{"id": "night", "type": "nightlog", "label": "NIGHT FEEDS", "from": "12 AM", "to": "6 AM",
 "marks": [{"time": "12:40"}, {"time": "3:50"}], "stamp": "MEMORY: WIPED", "captions": ["Two feeds last night."]}
```

#### `toolrun`: an agent at work, the ask types in, tool cards run and check off

| Field | Meaning |
| --- | --- |
| `app` | Window title, up to 20 characters (default `Claude`). |
| `ask`, `askAt` | 1 to 3 lines, up to 30 characters each, typed into a chat bubble. |
| `tools` | 1 to 3 of `{"tool": up to 12, "text": up to 28, "chips": up to 3 texts of 12, "at"}`: dots bounce, a check pops, the chips come in. |
| `done`, `doneAt` | Optional closing line, up to 28 characters. |

```json
{"id": "ask", "type": "toolrun", "ask": ["Write my standup."],
 "tools": [{"tool": "JIRA", "text": "3 tickets read", "chips": ["DEV-112 ✓"]}], "done": "✓ standup ready",
 "captions": ["So I asked Claude."]}
```

#### `stickies`: sticky notes slap onto the page, then an optional stamp

| Field | Meaning |
| --- | --- |
| `title` | Optional small label top left, up to 24 characters. |
| `notes` | 1 to 3 of `{"head": up to 12, "text": up to 48, "at"}`, in amber, mint and peach. |
| `stamp`, `stampAt` | Optional rubber stamp, up to 16 characters. |

```json
{"id": "notes", "type": "stickies", "title": "STANDUP NOTES",
 "notes": [{"head": "YESTERDAY", "text": "Fixed the login timeout"}, {"head": "TODAY", "text": "Payment webhook"}],
 "stamp": "NOT A TICKET", "captions": ["Ten seconds later."]}
```

#### `call`: a video call with a REC timer, teammate tiles, a tired-dad tile and reactions

| Field | Meaning |
| --- | --- |
| `label` | Call name in the top bar, up to 22 characters. |
| `seconds` | The REC timer counts up to this (1 to 3599). |
| `people` | 1 to 3 teammates, initials or short names up to 4 characters; a `YOU` tile is added. |
| `note`, `noteAt` | Optional pill under the call (up to 28 characters); the thumbs-up reactions come with it. |

```json
{"id": "call", "type": "call", "label": "Daily standup", "seconds": 45, "people": ["PM", "JO", "ANA"],
 "note": "nobody noticed ✓", "captions": ["Forty-five seconds. Done."]}
```

#### `voicenote`: dictation in a chat app, then the send arrow and a reply

| Field | Meaning |
| --- | --- |
| `app` | Window title, up to 20 characters (default `Claude`). |
| `lines` | 1 to 4 lines (up to 34 characters) of what was said; they appear while the mic records. |
| `seconds` | The recording timer counts up to this (1 to 599). |
| `recAt`, `stopAt` | Optional beats: recording starts, recording stops and the send arrow pops. |
| `reply`, `replyAt` | Optional reply that lands after Send, up to 28 characters. |

```json
{"id": "voice", "type": "voicenote", "lines": ["uhh yesterday… the login bug,", "Turn this into a 3-line standup."],
 "seconds": 24, "reply": "✓ Here's your standup", "captions": ["Tap the mic. Just ramble."]}
```

#### `fridge`: a doodle fridge opens on a few lonely items

| Field | Meaning |
| --- | --- |
| `tag` | Optional small label top left, up to 20 characters. |
| `items` | 1 to 6 of `{"icon": an emoji, "name": up to 12, "at"}` on the shelves. |
| `openAt` | Optional beat: the door swings open (default 0.7 s). |
| `bubble`, `bubbleAt` | Optional speech bubble under the fridge, up to 28 characters. |

```json
{"id": "fridge", "type": "fridge", "tag": "6:00 AM", "items": [{"icon": "🥚", "name": "3 eggs"}],
 "bubble": "Ano'ng kakainin natin?", "captions": ["Six a.m. Bukas ref."]}
```

#### `battery`: tired-parent cards whose batteries drain

| Field | Meaning |
| --- | --- |
| `people` | 1 or 2 of `{"name": up to 8, "look": "man" or "woman" (required, no default), "sleep": up to 10, "level": 0-100 (default 8), "at"}`. |
| `line`, `lineAt` | Optional big line underneath, up to 30 characters (`_coral_` markup). |

```json
{"id": "tired", "type": "battery", "people": [{"name": "DAD", "look": "man", "sleep": "3h sleep"}, {"name": "MOM", "look": "woman", "sleep": "2h sleep"}],
 "line": "Energy to cook: _0%_", "captions": ["Ako, three hours na tulog."]}
```

#### `photochat`: a photo, extra items by voice, then the typed prompt

| Field | Meaning |
| --- | --- |
| `app` | Window title, up to 20 characters (default `Claude`). |
| `photo`, `photoAt` | Caption under the dropped-in photo, up to 18 characters; `photoIcons` sets the emoji drawn in it. |
| `extras`, `extrasAt` | 0 to 4 items added by voice, up to 14 characters each, shown as chips. |
| `prompt`, `promptAt` | 1 to 4 lines, up to 32 characters, typed into a bubble; the send arrow follows. |

```json
{"id": "ask", "type": "photochat", "photo": "fridge.jpg", "extras": ["rice", "garlic"],
 "prompt": ["Plan our meals for the day."], "captions": ["Photo ng ref, send kay Claude."]}
```

#### `mealboard`: meal cards flip onto a 2x2 board

| Field | Meaning |
| --- | --- |
| `title` | Optional small label top left, up to 24 characters. |
| `meals` | 1 to 4 of `{"time": up to 10, "icon": an emoji, "name": up to 24, "note": up to 18, "at"}`. |
| `ribbon`, `ribbonAt` | Optional coral ribbon that slams across the board, up to 24 characters. |

```json
{"id": "plan", "type": "mealboard", "meals": [{"time": "BREAKFAST", "icon": "🍳", "name": "Sinangag + egg", "note": "10 min"}],
 "ribbon": "Cook once, eat twice", "captions": ["Wala pang one minute, may plano na."]}
```

#### `receipt`: a shopping receipt prints and adds up

| Field | Meaning |
| --- | --- |
| `title` | Optional header, up to 20 characters (default `SHOPPING LIST`). |
| `items` | 1 to 6 of `{"name": up to 16, "price": a number, "at"}`; the total adds itself up. |
| `note` | Optional small line under the total, up to 26 characters. |
| `stamp`, `stampAt` | An `EST.` stamp slams in; `"stamp": false` turns it off. |

```json
{"id": "list", "type": "receipt", "items": [{"name": "Pandesal", "price": 60}, {"name": "Kamatis", "price": 40}],
 "note": "estimate, check palengke", "captions": ["Plus a palengke list."]}
```

#### `budgetbar`: a weekly budget bar fills by category, then what's left pops in

| Field | Meaning |
| --- | --- |
| `label` | Optional small label top left, up to 24 characters (default `THIS WEEK`). |
| `cap` | The budget (a number above 0); shown as `/ ₱3,000` next to the spend. |
| `parts` | 1 to 4 of `{"name": up to 14, "amount": a number, "at"}`: each fills its share of the bar and adds a row; they may not add up past `cap`. The spend counts up as they land. |
| `leftAt` | Optional beat: the `LEFT: ₱...` pill (cap minus the parts) pops in. |
| `note` | Optional small line under the pill, up to 28 characters (label prices as estimates here). |

```json
{"id": "tally", "type": "budgetbar", "label": "BABY BUDGET · WEEK", "cap": 3000,
 "parts": [{"name": "Diapers", "amount": 899}, {"name": "Wipes", "amount": 378}],
 "note": "our receipts, rough est.", "captions": ["Ten seconds later, may breakdown na."]}
```

#### `povcard`: a POV hook, a ticking doodle clock and context chips

| Field | Meaning |
| --- | --- |
| `pov` | The POV line, up to 26 characters, after a coral `POV:` that slams in; `*teal*` and `_coral_` markup. |
| `time` | The time under the doodle clock, up to 8 characters (`10:04 PM`). The hour hand sits at ten; the minute hand creeps on through the scene. |
| `timeAt` | Optional beat: the clock pops in (default early in the scene). |
| `chips` | Optional 0 to 3 context chips beside the clock, up to 22 characters each: text, or `{"text", "at"}`. |

```json
{"id": "hook", "type": "povcard", "pov": "First long trip ni baby", "time": "10:04 PM",
 "chips": [{"text": "BUKAS: 9 AM–3 PM", "at": "c1"}, "Bahay ni Lola"], "captions": ["POV: bukas ang first long trip ni baby.", "Nine to three, kina Lola."]}
```

#### `bagspread`: everything from the bag on a bed, then a camera frame and a shutter flash

| Field | Meaning |
| --- | --- |
| `tag` | Optional small label above the bed, up to 24 characters. |
| `items` | 3 to 6 of `{"icon", "name": up to 14, "at"}`: cards that drop onto the bed (three per row). |
| `snapAt` | Optional beat: coral viewfinder corners close in and the shutter flashes (default 60% in). |
| `shot` | Optional pill text after the flash, up to 14 characters (default `1 photo`; a 📷 is added). |

```json
{"id": "spread", "type": "bagspread", "tag": "LAMAN NG DIAPER BAG", "snapAt": "c1",
 "items": [{"icon": "🍼", "name": "Bottle"}, {"icon": "🧻", "name": "Wipes"}, {"icon": "👕", "name": "1 onesie"}],
 "captions": ["Nilabas ko lahat sa kama.", "One photo lang."]}
```

#### `snapask`: + opens Camera / Photos / Files, the photo attaches, the prompt types, Send

| Field | Meaning |
| --- | --- |
| `app` | Optional window title, up to 20 characters (default `Claude`). |
| `photo` | The attached photo's file name, up to 18 characters. `photoIcons` (optional) are the emoji drawn in the thumbnail. |
| `plusAt`, `cameraAt`, `photoAt` | Optional beats: + is pressed and the menu opens, Camera lights up, the photo attaches. |
| `prompt` | 1 to 5 lines, up to 32 characters each, typed into the message box from `promptAt` (required). |
| `sendAt` | Optional beat: the send arrow is pressed (default just before the scene ends; typing is squeezed to finish first). |

```json
{"id": "ask", "type": "snapask", "photo": "diaper-bag.jpg", "cameraAt": "c0+1.2", "promptAt": "c1",
 "prompt": ["Tomorrow 9 AM-3 PM at Lola's.", "What's missing?"], "captions": ["Plus, Camera.", "Then I typed the plan."]}
```

#### `packcheck`: the reply as a bag check, seen items tick in, missing ones slide in

| Field | Meaning |
| --- | --- |
| `app` | Optional window title, up to 20 characters (default `Claude`). |
| `title` | Optional reply title, up to 26 characters (default `Here's your bag check`). |
| `haveHead`, `missHead` | Optional section labels, up to 18 characters (defaults `I CAN SEE ✓`, `MISSING +`). |
| `have` | 1 to 6 teal chips, up to 16 characters: text or `{"text", "at"}` (without beats they tick in 0.3 s apart). |
| `missing` | 1 to 4 coral rows, up to 30 characters: text or `{"text", "at"}`. |

```json
{"id": "check", "type": "packcheck", "have": ["Diapers ×6", "Wipes", "Bottle"],
 "missing": [{"text": "Spare outfits ×2", "at": "c1"}, {"text": "Changing pad", "at": "c2"}],
 "captions": ["Nakita niya lahat.", "Then: what's missing.", "Pati changing pad."]}
```

#### `nightmorning`: a night card and a morning card, checkbox rows tick, a stamp

| Field | Meaning |
| --- | --- |
| `tonight` | `{"head": up to 14, "items": 1 to 4}`: the night card with a rocking moon. Items are up to 20 characters, text or `{"text", "at"}`. |
| `morning` | Same shape: the morning card with a turning sun; it comes in just before its first item. |
| `stamp` | Optional stamp under the cards, up to 16 characters, at `stampAt` (default 80% in). |

```json
{"id": "split", "type": "nightmorning", "tonight": {"head": "PACK TONIGHT", "items": ["Spare outfits", "Changing pad"]},
 "morning": {"head": "GRAB AT 8 AM", "items": [{"text": "Feeding bag", "at": "c1"}]}, "stamp": "DOUBLE-CHECK",
 "captions": ["Tonight, lahat ng kaya na.", "Bukas ng umaga, feeding bag."]}
```

#### `seesaw`: result first, task blocks tip a seesaw, half of them hop across and it levels

| Field | Meaning |
| --- | --- |
| `line` | The headline over the seesaw, up to 26 characters; `*teal*` and `_coral_` markup. |
| `left`, `right` | `{"name": up to 8, "blocks": 1 to 4}`: each side's label and its task blocks (up to 12 characters, text or `{"text"}`). Every block lands on the left end first and tips the plank. |
| `hopAt` | Optional beat: the right side's blocks hop across one by one (default 45% in); the plank levels after the last one. |
| `stamp` | Optional stamp over the seesaw, up to 16 characters, at `stampAt` (never before the plank levels). |

```json
{"id": "hook", "type": "seesaw", "line": "8 tasks. *Hati na.*", "hopAt": "c1", "stamp": "SPLIT ✓",
 "left": {"name": "PAPA", "blocks": ["Palengke", "Basura"]}, "right": {"name": "MAMA", "blocks": ["Laba", "Bote"]},
 "captions": ["Eight tasks today.", "Hati na."]}
```

#### `taskpile`: a brain dump, task tags tumble into a messy heap while a counter climbs

| Field | Meaning |
| --- | --- |
| `tag` | Optional small label at the top, up to 24 characters. |
| `tasks` | 4 to 9 of `{"icon", "name": up to 14, "at"}`: tags that drop in at odd angles; the coral counter ticks up as each lands. |
| `count` | Optional label beside the counter, up to 14 characters (default `tasks`). |

```json
{"id": "pile", "type": "taskpile", "tag": "TUESDAY · 7 AM", "count": "tasks, 0 lista",
 "tasks": [{"icon": "🧺", "name": "Laba"}, {"icon": "🍼", "name": "Hugas bote"}, {"icon": "🥬", "name": "Palengke"}, {"icon": "🗑️", "name": "Basura"}],
 "captions": ["Lahat nasa utak ko."]}
```

#### `voicecup`: voice mode over coffee, the sound-wave button is tapped, an orb pulses, spoken lines float up

| Field | Meaning |
| --- | --- |
| `app` | Optional window title, up to 20 characters (default `Claude`). |
| `waveAt` | Optional beat: the sound-wave button is pressed and the orb appears (default 0.8 s). |
| `chip` | Optional chip in the window title bar, up to 22 characters (`VOICE MODE`). |
| `said` | 1 to 5 spoken lines, up to 46 characters each (English: what the viewer would say), text or `{"text", "at"}`; `*teal*` markup. |

```json
{"id": "talk", "type": "voicecup", "waveAt": 1.2, "chip": "VOICE MODE",
 "said": ["Today: laundry, bottles, market...", {"text": "Split it *fairly* between us.", "at": "c1"}],
 "captions": ["Sound wave icon. Voice mode.", "Split it fairly."]}
```

#### `dutyboard`: the reply as a two-column duty board, rows tick in, a shared row spans both, a swap chip

| Field | Meaning |
| --- | --- |
| `app`, `title` | Optional window title (20) and reply title (26, default `Today's split:`). |
| `left`, `right` | `{"name": up to 8, "items": 1 to 4}`: each person's column; items up to 16 characters, text or `{"text", "at"}`. |
| `leftLook`, `rightLook` | Required, `"man"` or `"woman"`: the face drawn on each column (mom is a woman). |
| `together` | Optional 0 to 2 shared rows across both columns, up to 22 characters. |
| `ask` | Optional coral chip at the bottom, up to 26 characters (a follow-up like a swap), at `askAt` (default 82% in). |

```json
{"id": "board", "type": "dutyboard", "leftLook": "man", "rightLook": "woman",
 "left": {"name": "PAPA", "items": ["Palengke", "Basura"]}, "right": {"name": "MAMA", "items": ["Laba", {"text": "Hugas bote", "at": "c1"}]},
 "together": ["Bath ni baby, 5 PM"], "ask": "“Swap lunch & palengke?”", "captions": ["Ayun.", "Together kami."]}
```

#### `sendshot`: a screenshot flash, the shot lands in a chat to the partner, a typing bubble, a reply and a reaction

| Field | Meaning |
| --- | --- |
| `to` | The chat's name, up to 14 characters; `toLook` (required, `"man"` or `"woman"`) picks the face. |
| `caption` | Optional text under the screenshot in the sent bubble, up to 22 characters. |
| `reply` | The partner's reply, up to 20 characters, at `replyAt` (default 60% in; a typing bubble comes first). |
| `react` | Optional emoji reaction on the sent bubble, just after the reply. |
| `note` | Optional pill under the chat, up to 28 characters, at `noteAt`. `snapAt` and `sentAt` move the flash and the sent bubble. |

```json
{"id": "send", "type": "sendshot", "to": "Mama 💛", "toLook": "woman", "caption": "Today's split 🙏", "reply": "Deal 👍", "react": "❤️",
 "replyAt": "c1", "captions": ["Screenshot, send kay Mama.", "Deal."]}
```

#### `memjar`: a question to the viewer, memory slips drop into a jar, then a fog rolls over them

| Field | Meaning |
| --- | --- |
| `line` | The question, up to 26 characters; `*teal*` and `_coral_` markup. |
| `slips` | 2 to 5 memory slips, up to 12 characters each (text or `{"text", "at"}`), that drop into the jar. |
| `fog` | Optional chip that pops over the fogged jar, up to 20 characters. `fogAt` sets when the fog rolls in. |

```json
{"id": "hook", "type": "memjar", "line": "Day 3 ni baby mo?", "slips": ["Day 3 ?", "Day 9 ?", "Day 18 ?"],
 "fog": "Malabo na 😅", "fogAt": "c1", "captions": ["Ano'ng ginawa ni baby nung day three?", "Hindi mo na maalala, 'no?"]}
```

#### `monthcal`: a month calendar, marked days light up with an icon and a callout chip, then a stamp

| Field | Meaning |
| --- | --- |
| `title` | Optional header, up to 16 characters (default `MONTH 1`). |
| `days` | How many day cells to draw, 28 to 31. |
| `marks` | 1 to 4 of `{"day", "icon", "label", "at"}`: the day number, an emoji, a label up to 16 characters. |
| `stamp` | Optional stamp, up to 16 characters; `stampAt` sets when it slams. |

```json
{"id": "month", "type": "monthcal", "title": "MONTH 1", "days": 30,
 "marks": [{"day": 3, "icon": "✋", "label": "Hawak daliri"}, {"day": 18, "icon": "😊", "label": "First smile"}],
 "stamp": "1 MONTH ✓", "captions": ["One month na si baby.", "Ang bilis makalimutan."]}
```

#### `nightmic`: night dictation, the mic is tapped and pulses, dictated lines fill the input, Send

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 5 dictated lines, up to 34 characters each (text or `{"text", "at"}`). English or Tagalog (dictation supports Tagalog, in beta, since 2026-12-17). |
| `app` | Optional window title, up to 20 characters (default `Claude`). |
| `chip` | Optional chip in the night sky, up to 22 characters. |
| `micAt`, `sendAt` | When the mic is tapped and when the send arrow is pressed. |

```json
{"id": "dictate", "type": "nightmic", "chip": "🎙️ DICTATION · EN", "micAt": "c0+1",
 "lines": ["She turns one month today.", "Day 3: she held my finger.", "Write her a short letter from me."],
 "sendAt": "c1+2", "captions": ["Pagkatulog niya, tap the mic.", "Sinabi ko ang moments, in English."]}
```

#### `letterfold`: the reply as a letter, a pen writes it in, the sign, a heart seal and a note

| Field | Meaning |
| --- | --- |
| `greet` | The greeting, up to 20 characters. |
| `lines` | 1 to 5 lines, up to 32 characters each (text or `{"text", "at"}`), written in one after another. |
| `sign` | The signature, up to 16 characters. |
| `tag` | Optional small label above the letter, up to 20 characters. |
| `note` | Optional chip under the envelope, up to 28 characters; `noteAt` sets when. |

```json
{"id": "letter", "type": "letterfold", "tag": "FROM PAPA · MONTH 1", "greet": "Dear anak,",
 "lines": ["On day 3 you held my finger,", "and I forgot I was tired."], "sign": "— Papa",
 "note": "Read it. Fix what's off. ✍️", "captions": ["Ayun: isang sulat para sa kanya.", "Binasa ko, inayos ang mali."]}
```

#### `onehand`: a funny baby moment, a laptop with the team chat, a baby's hand grabs dad's finger, gibberish types

| Field | Meaning |
| --- | --- |
| `line` | The headline, up to 26 characters (`*teal*`, `_coral_`). |
| `typed` | The gibberish that types into the chat input in bursts, up to 28 characters; `typeAt` sets when. |
| `chip` | Optional chip under the headline, up to 20 characters. |
| `note` | Optional coral chip under the laptop, up to 20 characters; `noteAt` sets when. |

```json
{"id": "hook", "type": "onehand", "line": "Standup in *5 minutes.*", "chip": "⏰ 8:55 AM",
 "typed": "asdfg;;; kkkkk nnnn 👶", "note": "One hand. 😅", "captions": ["Standup in 5 minutes.", "Ayan ang result."]}
```

#### `armmic`: dictation with a baby on one arm, a morning sun, the mic pulses, dictated bubbles fill in, Send

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 5 dictated lines, up to 34 characters each (text or `{"text", "at"}`); the last one is the ask (amber). English or Tagalog (dictation supports Tagalog, in beta, since 2026-12-17). |
| `app` | Optional phone title, up to 20 characters (default `Claude`). |
| `chip` | Optional chip beside the sun, up to 22 characters. |
| `safe` | Optional safety chip under the baby, up to 26 characters; `safeAt` sets when. |
| `micAt`, `sendAt` | When the mic is tapped and when the send arrow is pressed. |

```json
{"id": "dictate", "type": "armmic", "chip": "🎙️ DICTATION · EN", "micAt": "c0+1",
 "lines": ["Yesterday I finished the login.", "Turn this into a 3-line standup:"], "sendAt": "c1+2",
 "safe": "🔒 No client secrets", "captions": ["Claude app, tap the mic.", "Turn this into a 3-line standup."]}
```

#### `standup3`: the reply as a standup, a grey ramble squeezes into a card, three labeled rows flip in, a stamp

| Field | Meaning |
| --- | --- |
| `rows` | 1 to 3 rows `{"label", "text", "at"}`: label up to 10 characters (teal, amber, coral), text up to 26. |
| `title` | Optional card title, up to 22 characters (default `Standup update`). |
| `stamp` | Optional stamp, up to 14 characters; `stampAt` sets when. |
| `note` | Optional chip under the card, up to 28 characters; `noteAt` sets when. |

```json
{"id": "reply", "type": "standup3", "rows": [{"label": "YESTERDAY", "text": "Finished the login page."},
 {"label": "TODAY", "text": "Fixing the export bug."}, {"label": "BLOCKER", "text": "Waiting on design files."}],
 "stamp": "3 LINES ✓", "note": "Read it. Fix what's off. ✍️", "captions": ["Ayun: three lines.", "Claude can make mistakes."]}
```

#### `callread`: a video call, teammate tiles, the parent's tile with the baby, lines light up as read, reactions

| Field | Meaning |
| --- | --- |
| `look` | Who the parent in the big tile is: `"man"` or `"woman"` (required). |
| `lines` | 1 to 3 lines, up to 26 characters each (text or `{"text", "at"}`), lit one by one from `readAt`. |
| `names` | Optional 1 to 3 teammate names, up to 8 characters (default Ana, Ben, Jo). |
| `title` | Optional call title, up to 24 characters. |
| `react` | Optional reaction emoji on each teammate tile once the reading ends. |
| `chip` | Optional chip under the call, up to 22 characters; `chipAt` sets when. |

```json
{"id": "call", "type": "callread", "look": "man", "lines": ["Yesterday: login, done.", "Today: the export bug."],
 "react": "👍", "chip": "Walang typing ✓", "captions": ["Basahin lang, karga si baby.", "Walang typing."]}
```

#### `pagestuck`: a bold-number hook, a book stuck on one page with a ribbon, a day counter climbs, z's float up

| Field | Meaning |
| --- | --- |
| `line` | The headline, up to 26 characters (`*teal*`, `_coral_`). |
| `page` | The circled page number on the book, up to 3 characters. |
| `days` | Whole number 1 to 999 the flip calendar counts up to; `daysLabel` optional, up to 14 (default `DAYS`). |
| `chip` | Optional amber chip under the headline, up to 22 characters. |
| `note` | Optional coral chip under the book, up to 24 characters; `noteAt` sets when. |

```json
{"id": "hook", "type": "pagestuck", "line": "*Page 12.* _1 month._", "page": "12", "days": 30, "daysLabel": "DAYS NA",
 "chip": "📖 Every night", "note": "😴 Tulog agad.", "captions": ["Page twelve.", "Tulog na ako bago matapos."]}
```

#### `cribside`: night by the crib, + opens Camera / Photos / Files, the photo attaches, the prompt types, Send

| Field | Meaning |
| --- | --- |
| `photo` | The attached photo's file name, up to 18 characters. |
| `prompt` | 1 to 4 typed lines, up to 34 characters each (text or `{"text", "at"}`). |
| `pick` | Optional menu item that flashes: `Camera`, `Photos` (default) or `Files`. |
| `app` | Optional phone title, up to 20 characters (default `Claude`). |
| `chip` | Optional chip under the moon window, up to 22 characters. |
| `safe` | Optional card beside the phone, up to 26 characters; `safeAt` sets when. |
| `plusAt`, `photoAt`, `promptAt`, `sendAt` | When + is tapped, the photo attaches, the prompt starts typing, Send. |

```json
{"id": "snap", "type": "cribside", "chip": "🤫 Tahimik lang", "photo": "page-12.jpg", "pick": "Photos",
 "prompt": ["Explain this page in 3 simple", "points. Then quiz me."], "safe": "📖 Your own book or notes",
 "captions": ["Pagkatulog niya, Claude app.", "Tap +, Photos."]}
```

#### `explain3`: the page photo gets highlighted, shrinks into a card, numbered points flip in and their bulbs light

| Field | Meaning |
| --- | --- |
| `points` | 1 to 3 `{"text": up to 26, "at"}`. |
| `title` | Optional card title, up to 22 characters (default `In 3 simple points`). |
| `page` | Optional page label on the photo and thumbnail, up to 3 characters. |
| `note` | Optional chip under the card, up to 28 characters; `noteAt` sets when. |

```json
{"id": "explain", "type": "explain3", "title": "Page 12, simply", "page": "12",
 "points": [{"text": "Start tiny.", "at": "c0+1.8"}, {"text": "Same time, same place.", "at": "c1"}],
 "note": "Check it vs. the book ✍️", "captions": ["Three simple points.", "Claude can make mistakes."]}
```

#### `quizcard`: one question at a time, a flashcard flips in, the typed answer, a tick or a cross, score dots

| Field | Meaning |
| --- | --- |
| `rounds` | 1 to 3 `{"q": up to 30 (markup), "a": up to 24, "at"}`; optional `"wrong": true` (coral cross) and `follow` (a follow-up bubble, up to 18). |
| `title` | Optional mono tag, up to 20 characters (default `QUIZ · ONE AT A TIME`). |
| `chip` | Optional teal chip, up to 24 characters; `chipAt` sets when. |

```json
{"id": "quiz", "type": "quizcard", "rounds": [{"q": "Why start *tiny?*", "a": "So it's easy to repeat.", "at": "c0+0.6"},
 {"q": "When do you do it?", "a": "When I feel like it?", "wrong": true, "follow": "Why not? 🤔", "at": "c1"}],
 "chip": "Page 20 na 📖", "captions": ["Isang tanong, isang sagot.", "Mali? Why not?"]}
```

#### `aislewin`: result first, a store floor plan, a cart rolls one clean loop past every section and each one ticks

| Field | Meaning |
| --- | --- |
| `line` | The headline, up to 26 characters (`*teal*`, `_coral_`). |
| `sections` | 3 to 5 section names, up to 14 characters each (an emoji first reads well). The cart passes them in order. |
| `note` | Optional amber chip under the headline, up to 24 characters; `noteAt` sets when. |
| `chip` | Optional teal chip in the middle of the map, up to 22 characters; `chipAt` sets when (the cart reaches OUT just before it). |

```json
{"id": "hook", "type": "aislewin", "line": "*Isang ikot* _lang._",
 "sections": ["🥬 Produce", "🍗 Meat & fish", "🥛 Dairy", "🍼 Baby", "🧻 Household"],
 "note": "📝 1 list · 5 sections", "chip": "✓ Walang balikan", "chipAt": "c1",
 "captions": ["Isang ikot lang sa grocery.", "Ganito ko ginawa."]}
```

#### `listscraps`: the list lives everywhere, scraps drop in, a back-and-forth scribble draws across them

| Field | Meaning |
| --- | --- |
| `scraps` | 2 or 3 `{"from": up to 16, "items": 1 to 3 (up to 16 each), "at"}`; optional `kind`: `"note"` (sticky), `"chat"` (bubble) or `"receipt"` (default by order). |
| `back` | Optional coral label of the scribble, up to 28 characters; `backAt` sets when the scribble draws. |
| `chip` | Optional amber chip, up to 26 characters; `chipAt` sets when. |

```json
{"id": "mess", "type": "listscraps", "scraps": [{"from": "📌 REF NOTE", "items": ["Milk", "Diapers"], "at": "c0+0.6"},
 {"from": "💬 CHAT NI MISIS", "items": ["Wipes", "Bangus"], "at": "c1"}], "back": "↩ Dairy → gulay → dairy", "backAt": "c2",
 "captions": ["Nakakalat ang list.", "Sa ref, sa chat.", "Dairy, gulay, dairy ulit."]}
```

#### `doormic`: morning dictation by the front door, a rec dot and timer, the ask and the list fill the field, Send

| Field | Meaning |
| --- | --- |
| `ask` | 1 to 4 lines, up to 32 characters each, shown in amber first (the request). Strings or `{"text", "at"}`. |
| `lines` | 1 to 4 lines, up to 32 characters each (the dictated list). English or Tagalog (dictation supports Tagalog, in beta, since 2026-12-17). Keep `ask` plus `lines` to 7 so the phone holds them. |
| `micAt`, `sendAt` | When the mic is tapped and when Send is pressed. |
| `app` | Optional phone title, up to 20 characters (default `Claude`). |
| `chip` | Optional time chip in the room, up to 22 characters. |
| `safe` | Optional note card beside the phone, up to 26 characters; `safeAt` sets when. |

```json
{"id": "dictate", "type": "doormic", "chip": "☀️ 7:30 AM", "micAt": "c0+1.5",
 "ask": ["Sort my grocery list by store", "section. Make it a checklist."],
 "lines": [{"text": "Here's my list: diapers,", "at": "c1"}, {"text": "onions, milk, wipes.", "at": "c1+1"}],
 "sendAt": "c2", "safe": "🎙️ English lang sa mic", "captions": ["Tap the mic.", "Sinabi ko lahat.", "Send."]}
```

#### `aislesort`: the reply by store section, item tags fly in from a heap into their rows, a highlight walks the aisles

| Field | Meaning |
| --- | --- |
| `groups` | 2 to 5 `{"name": up to 14, "items": 1 to 3 (up to 14 each), "at"}`. Items show with an empty ☐ (text, not a tappable box). |
| `title` | Optional card title, up to 26 characters (default `Grocery list, by section`). |
| `scanAt` | Optional: when the highlight starts walking down the rows. |
| `note` | Optional mono note under the card, up to 30 characters; `noteAt` sets when. |

```json
{"id": "reply", "type": "aislesort", "groups": [{"name": "🥬 Produce", "items": ["Onions", "Tomatoes"], "at": "c0+1"},
 {"name": "🥛 Dairy", "items": ["Milk", "Eggs"], "at": "c0+2"}], "scanAt": "c1", "note": "✍️ Read it before you go",
 "captions": ["Naka-group na by section.", "Isang tingin bawat aisle."]}
```

#### `shiftq`: a question to the viewer, a night clock near 3 AM, two parent tiles, a "?" hops between them, then both light up

| Field | Meaning |
| --- | --- |
| `ask` | The question, up to 24 characters (`*teal*`, `_coral_`). |
| `time` | Optional time chip under the clock, up to 8 characters. |
| `who` | Optional two names, up to 10 characters each: the man's tile first, then the woman's (default `Ikaw?`, `Si misis?`). |
| `tie` | Optional coral chip, up to 22 characters; at `tieAt` both tiles glow and both pairs of eyes open. |

```json
{"id": "hook", "type": "shiftq", "ask": "*Sino* ang _gising?_", "time": "3:00 AM", "who": ["Ikaw?", "Si misis?"],
 "tie": "😵 Pareho.", "tieAt": "c1", "captions": ["Sino ang gising mamayang 3 AM?", "Sa amin dati? Pareho."]}
```

#### `bothup`: both parents in one bed by the crib; at each cry both pairs of eyes snap open, a clock chip and a counter

| Field | Meaning |
| --- | --- |
| `cries` | 1 to 4 times, up to 8 characters each (strings or `{"text", "at"}`). At each one the crib shakes, "UWAA!" pops, both heads lift. |
| `count` | Optional counter label, up to 18 characters (default `Both up`); the number climbs with each cry. |
| `chip` | Optional amber chip, up to 26 characters; `chipAt` sets when. |

```json
{"id": "both", "type": "bothup", "cries": [{"text": "11:40 PM", "at": "c0+1"}, {"text": "2:15 AM", "at": "c1"}],
 "count": "Both up", "chip": "🧟 Dalawang zombie", "chipAt": "c1",
 "captions": ["Iiyak si baby, sabay kaming babangon.", "Kinabukasan, dalawang zombie."]}
```

#### `couchmic`: evening dictation on the couch, a lamp clicks on, the mic pulses, the ask and the lines fill the field, Send

| Field | Meaning |
| --- | --- |
| `ask` | 1 to 5 lines, up to 32 characters each, in amber (the request). Strings or `{"text", "at"}`. |
| `lines` | 1 to 4 lines, up to 32 characters each (the details). English or Tagalog (dictation supports Tagalog, in beta, since 2026-12-17). `ask` plus `lines` at most 7. |
| `micAt`, `sendAt` | When the mic is tapped and when Send is pressed. |
| `app` | Optional phone title, up to 20 characters (default `Claude`). |
| `chip` | Optional time chip in the room, up to 22 characters. |
| `safe` | Optional note card beside the phone, up to 26 characters; `safeAt` sets when. |

```json
{"id": "dictate", "type": "couchmic", "chip": "🌙 8:30 PM", "micAt": "c0+1.5",
 "ask": ["Split tonight's night shift", "with my wife, 9 PM to 7 AM."], "lines": [{"text": "My meeting is at 9 AM,", "at": "c1"}],
 "sendAt": "c2", "safe": "🎙️ English lang sa mic", "captions": ["Tap the mic.", "Sinabi ko lahat.", "Send."]}
```

#### `shiftbar`: the reply as a night timeline, on-duty blocks grow in two lanes while the other lane sleeps, a handoff pin

| Field | Meaning |
| --- | --- |
| `people` | Two `{"name": up to 10, "look": "man" or "woman"}`; each lane gets that face. |
| `startHour`, `hours` | Optional first hour (0 to 23, default 21 = 9 PM) and span (4 to 12, default 10); hour ticks label the axis. |
| `shifts` | 2 to 4 `{"who": 0 or 1, "from", "to", "label"?, "at"}`: hours from `start`. The other lane shows the same hours asleep. Label up to 14 characters. |
| `handoff` | Optional pin label, up to 16 characters, where one shift ends and the next begins; `handoffAt` sets when. |
| `title` | Optional card title, up to 26 characters. |
| `lines` | Optional 1 to 3 plain lines of the plan, up to 30 characters each. |
| `note` | Optional mono note under the card, up to 30 characters; `noteAt` sets when. |

```json
{"id": "reply", "type": "shiftbar", "people": [{"name": "You", "look": "man"}, {"name": "Wife", "look": "woman"}],
 "shifts": [{"who": 0, "from": 0, "to": 5, "at": "c0"}, {"who": 1, "from": 5, "to": 10, "at": "c0+1.5"}],
 "handoff": "🔁 Handoff 2 AM", "lines": ["9PM–2AM: you on, she sleeps"], "note": "✍️ Read it first",
 "captions": ["Ako muna, 9 to 2.", "Si misis, 2 to 7."]}
```

#### `phonepeek`: a "watch this" cold open, a waiting room, a phone in hand whose Code session lines scroll in

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 6 session activity lines, up to 26 characters each, in mono. Strings or `{"text", "at"}`. |
| `session` | Optional session name in the phone header, up to 20 characters. |
| `place` | Optional place chip, up to 22 characters. |
| `wait` | Optional coral wait chip, up to 18 characters; `waitAt` sets when. |
| `chip` | Optional amber chip, up to 26 characters; `chipAt` sets when. |

```json
{"id": "cold", "type": "phonepeek", "place": "🏥 Pedia clinic", "wait": "⏳ 30 min pa", "session": "mylaptop-happy-otter",
 "lines": ["● Reading invoice.js", {"text": "✓ Found the date bug", "at": "c1"}], "chip": "👀 Sa phone ko 'to", "chipAt": "c2",
 "captions": ["Watch this.", "Thirty minutes pa.", "Tuloy si Claude."]}
```

#### `qrbeam`: a laptop types the command, the space key presses, a QR code pops, a phone scans it and connects

| Field | Meaning |
| --- | --- |
| `command` | The terminal command, up to 24 characters; `typeAt` sets when it types. |
| `hint` | Optional grey hint line under it, up to 24 characters (default `space → QR code`). |
| `spaceAt`, `scanAt` | When the space key is pressed (the QR code pops right after) and when the phone connects. |
| `session` | Optional session name on the phone, up to 20 characters. |
| `chip` | Optional amber chip, up to 26 characters; `chipAt` sets when. |

```json
{"id": "desk", "type": "qrbeam", "command": "claude remote-control", "typeAt": "c0+1", "spaceAt": "c1", "scanAt": "c2+1",
 "session": "mylaptop-happy-otter", "chip": "📱 Claude app → Code tab", "captions": ["Type the command.", "Spacebar.", "Scan."]}
```

#### `approvetap`: the Code tab on the phone, a permission card, a finger taps allow, steps tick, a screenshot attaches

| Field | Meaning |
| --- | --- |
| `ask` | The permission question, up to 22 characters; `cardAt` sets when the card comes in, `tapAt` when allow is tapped. |
| `allow`, `deny` | Optional button labels, up to 8 characters (default `Allow`, `Deny`). |
| `session` | Optional header title, up to 20 characters. |
| `msg` | Optional message bubble, up to 28 characters; `msgAt` sets when. |
| `steps` | Optional 1 to 3 progress lines, up to 26 characters, ticked after the tap. Strings or `{"text", "at"}`. |
| `attach` | Optional attachment chip name, up to 18 characters; `attachAt` sets when. |

```json
{"id": "steer", "type": "approvetap", "msg": "Fix the invoice date bug.", "ask": "Edit invoice.js?", "tapAt": "c1+2",
 "steps": ["Editing invoice.js"], "attach": "bug.png", "attachAt": "c2", "captions": ["Code tab.", "Tap, allow.", "Attach a screenshot."]}
```

#### `laptopawake`: the catch, a plugged-in laptop at home glows, a sticky slaps on, a phone window, rules tick in

| Field | Meaning |
| --- | --- |
| `rules` | 1 to 3 rule rows, up to 30 characters each, ticked one by one. Strings or `{"text", "at"}`; `rulesAt` sets when the card comes in. |
| `sticky` | Optional sticky note on the house, up to 10 characters; `stickyAt` sets when. |
| `screen` | Optional text on the laptop screen, up to 14 characters (default `claude`). |
| `phone` | Optional label on the phone, up to 16 characters (default `Window lang`). |
| `plan` | Optional amber plan chip, up to 26 characters; `planAt` sets when. |

```json
{"id": "truth", "type": "laptopawake", "sticky": "STAY ON", "rules": ["Laptop on, not shut down", "claude still running"],
 "plan": "💳 Claude Pro and up", "captions": ["Isang catch.", "Bintana lang ang phone."]}
```

#### `packmyth`: a myth hook, two diaper packs on a beam that tips toward the big one, then a stamp

| Field | Meaning |
| --- | --- |
| `ask` | The question, up to 24 characters (`*teal*` / `_coral_` markup), rising word by word. |
| `packs` | Two labels, up to 8 characters each: the small pack first, then the big one. |
| `tag` | Optional starburst on the big pack, up to 10 characters. |
| `stamp` | Optional coral stamp across the big pack, up to 14 characters; `stampAt` sets when (the beam levels). |
| `chip` | Optional chip under the beam, up to 26 characters; `chipAt` sets when. |

```json
{"id": "hook", "type": "packmyth", "ask": "Mas malaki, *mas sulit?*", "packs": ["40 pcs", "64 pcs"], "tag": "SULIT!",
 "stamp": "HINDI PALAGI", "stampAt": "c1", "chip": "🧮 Tingnan ang per piece", "chipAt": "c1+1",
 "captions": ["Mas malaking pack, mas sulit?", "Hindi palagi."]}
```

#### `cartnight`: a night strip with a sale countdown, a phone cart whose rows slide in, a screenshot flash

| Field | Meaning |
| --- | --- |
| `badge` | Optional sale badge on the night strip, up to 22 characters; a countdown under it ticks down by the second. |
| `items` | 2 to 4 `{"name": up to 16, "pcs": up to 8, "price": up to 8, "at"}`: cart rows with a pack doodle and a check. |
| `snapAt` | When the screenshot flash and the "saved" toast happen (default near the end). |
| `chip` | Optional thought card beside the phone, up to 24 characters; `chipAt` sets when. |

```json
{"id": "cart", "type": "cartnight", "badge": "⏰ 12.12 sale bukas",
 "items": [{"name": "Diapers", "pcs": "40 pcs", "price": "₱599", "at": "c0+1"}, {"name": "Diapers Jumbo", "pcs": "64 pcs", "price": "₱999"}],
 "chip": "🤔 Alin ang sulit?", "chipAt": "c1", "snapAt": "c1+1", "captions": ["Puno na ang cart ko.", "Screenshot muna."]}
```

#### `shotpick`: + opens Camera / Photos / Files, a photo grid, the screenshot flies into the composer, the prompt types, Send

| Field | Meaning |
| --- | --- |
| `prompt` | 1 to 5 lines, up to 32 characters each, typed in amber after the screenshot attaches. Strings or `{"text", "at"}`. |
| `plusAt`, `pickAt`, `attachAt`, `sendAt` | When + is tapped, Photos is picked (the grid opens and the screenshot gets a check), the screenshot lands in the composer, and Send is pressed. |
| `file` | Optional file chip name, up to 14 characters (default `cart.png`). |
| `chip` | Optional card beside the phone, up to 22 characters; `chipAt` sets when. |

```json
{"id": "ask", "type": "shotpick", "plusAt": "c0+0.5", "pickAt": "c0+1.5", "attachAt": "c1", "file": "cart.png",
 "prompt": [{"text": "Price per piece for each,", "at": "c1+0.5"}, "cheapest first."], "sendAt": "c2", "chip": "🖼️ + → Photos",
 "captions": ["Tap plus, Photos.", "Type the ask.", "Send."]}
```

#### `unitrank`: the reply as a price-per-piece race, bars grow, a flag drops, the cheapest row turns green with a trophy

| Field | Meaning |
| --- | --- |
| `rows` | 2 to 4 `{"name": up to 14, "math": up to 16 (optional), "per": up to 8, "value": number, "tag": up to 20 (optional), "at"}`, in the order the reply ranks them. Bar length follows `value` (shortest = cheapest). |
| `bestRow`, `best`, `bestAt` | Optional index of the cheapest row, its label (up to 22 characters, default `🏆 Cheapest per piece`) and when it lights up. |
| `title` | Optional card title, up to 24 characters (default `Price per piece`). |
| `note` | Optional mono note under the card, up to 30 characters; `noteAt` sets when. Label sample prices here. |

```json
{"id": "reply", "type": "unitrank", "rows": [{"name": "2×40 bundle", "math": "₱1,099 ÷ 80", "per": "₱13.74", "value": 13.74, "at": "c0"},
 {"name": "64 pcs", "math": "₱999 ÷ 64", "per": "₱15.61", "value": 15.61, "tag": "Biggest pack", "at": "c0+1"}],
 "bestRow": 0, "bestAt": "c1", "note": "🧮 Sample prices · check math", "captions": ["Ayun.", "Pinakamura: the bundle."]}
```


#### `nightfeed`: a POV hook at night, a dark room with a ticking clock, a rocking baby, a face-down phone, a glowing cloud

| Field | Meaning |
| --- | --- |
| `pov` | The POV line, up to 26 characters (`*teal*` / `_coral_` markup), rising word by word. |
| `time` | Optional clock label, up to 8 characters (default `3:02 AM`); the wall clock's second hand ticks every second. |
| `phone` | Optional tag over the face-down phone, up to 14 characters (default `📵 Inbox`). |
| `chip` | Optional chip at the bottom of the room, up to 26 characters; at `chipAt` a small cloud in the window glows with a pulsing ring. |

```json
{"id": "hook", "type": "nightfeed", "pov": "POV: *3 a.m. feeding.*", "time": "3:02 AM", "phone": "📵 Inbox",
 "chip": "👀 Pero may nagbabantay", "chipAt": "c1", "captions": ["POV: 3 a.m. feeding.", "Pero may nagbabantay."]}
```

#### `watchloop`: a message card types the instruction, a cloud computer with wired app cards keeps turning while the phone and laptop go dark

| Field | Meaning |
| --- | --- |
| `title` | Optional label above the card, up to 22 characters (default `🤝 CLAUDE DUET`). |
| `prompt` | 1 to 7 lines, up to 32 characters each, typed in amber. Strings or `{"text", "at"}`. |
| `apps` | 2 or 3 app word-cards, up to 12 characters each (words only, no logos), wired to the cloud with running dots. |
| `every` | Optional label under the cloud, up to 20 characters. |
| `off`, `offAt` | Optional dark pill under the devices, up to 14 characters; at `offAt` the phone and laptop screens go dark with z's. |

```json
{"id": "watch", "type": "watchloop", "prompt": [{"text": "Watch my client emails", "at": "c1"}, "and calendar."],
 "apps": ["✉️ Gmail", "📅 Calendar"], "every": "⏱ every few hours", "off": "OFF pero tuloy", "offAt": "c2",
 "captions": ["Claude Duet.", "Bantayan mo.", "Tuloy siya."]}
```

#### `firstping`: a sunrise strip, a phone that buzzes, a notification banner that grows into a brief

| Field | Meaning |
| --- | --- |
| `sky` | Optional sunrise strip text, up to 20 characters. |
| `from`, `banner` | Banner sender (up to 14, default `Claude Duet`) and text (up to 28); `pingAt` sets when it drops. |
| `title` | Optional brief title, up to 18 characters (default `MORNING BRIEF`). |
| `items` | 2 to 4 `{"kind": "clash" \| "invoice" \| "reply", "text": up to 28, "icon", "at"}` rows with a kind color bar. |

```json
{"id": "ping", "type": "firstping", "banner": "3 things need you today.", "pingAt": "c0+1",
 "items": [{"kind": "clash", "text": "2 meetings clash at 10 AM", "at": "c1"}, {"kind": "invoice", "text": "2 invoices overdue"}],
 "captions": ["Siya ang unang nag-message.", "Isang clash, dalawang invoice."]}
```

#### `okfirst`: a draft email waiting for approval, one word edited, Approve, a SENT stamp, a plan chip and a usage meter

| Field | Meaning |
| --- | --- |
| `tag` | Optional label above the card, up to 26 characters (default `DRAFT · WAITING FOR YOU`). |
| `to`, `subject` | Recipient (optional, up to 18, default `Client`) and subject (up to 26). |
| `lines` | 1 to 3 body lines, up to 30 characters each. |
| `edit`, `editAt` | Optional `{"from", "to"}` (up to 12 each): `from` must be a whole word of a line; at `editAt` it is struck and replaced. |
| `approveAt`, `stamp` | When Approve is tapped and the stamp (up to 10, default `SENT ✓`) slams on the card. |
| `plan`, `planAt`, `meter`, `meterAt` | Optional plan chip (up to 24) and usage meter label (up to 22) whose notches fill one by one. |

```json
{"id": "approve", "type": "okfirst", "subject": "Reminder: Invoice #0312", "lines": ["Please settle it ASAP 🙂"],
 "edit": {"from": "ASAP", "to": "this week"}, "editAt": "c1", "approveAt": "c1+1.2", "plan": "💳 Claude Pro and up", "planAt": "c2",
 "meter": "⚡ Usage: checks count", "meterAt": "c2+1", "captions": ["Nagpapa-approve muna.", "Edit, send.", "Pro and up."]}
```

#### `lidshut`: a bold-claim hook, a laptop's lid slams shut while a cloud's gears keep turning, a "still coding" stamp

| Field | Meaning |
| --- | --- |
| `claim` | The claim, up to 42 characters (`*teal*` / `_coral_` markup), rising word by word. |
| `lines` | Optional 1 to 4 code lines on the laptop screen, up to 22 characters each. |
| `shutAt` | When the lid slams shut (the laptop shakes, z's float up). |
| `stamp`, `stampAt` | Optional coral stamp over the cloud, up to 18 characters (default `STILL CODING…`; `""` hides it). |
| `chip`, `chipAt` | Optional amber chip, up to 26 characters. |

```json
{"id": "hook", "type": "lidshut", "claim": "Sarado ang laptop. *Nagko-code pa rin.*", "lines": ["fix invoice date…"],
 "shutAt": "c0+1.3", "stampAt": "c0+2.6", "chip": "☁️ Cloud session", "chipAt": "c1", "captions": ["Sarado na.", "Cloud session lang."]}
```

#### `repopick`: the Code tab on a phone, a repo list, one row picked, the task types into the composer, Send

| Field | Meaning |
| --- | --- |
| `title` | Optional label above the phone, up to 22 characters (default `📱 CLAUDE APP · CODE TAB`). |
| `repos` | 2 to 4 repository names, up to 22 characters; exactly one is `{"name", "pick": true}`. `pickAt` sets when it is picked. |
| `branch` | Optional branch chip, up to 12 characters (default `main`). |
| `prompt` | 1 to 4 task lines, up to 30 characters each. Strings or `{"text", "at"}`. |
| `mode` | Optional permission-mode chip, up to 16 characters (default `Accept edits`). |
| `sendAt`, `sent` | When Send is tapped, and the chip that pops after (up to 24, default `☁️ Running in the cloud`). |
| `chip`, `chipAt` | Optional amber chip under the phone, up to 26 characters. A baby's hand holds the side of the phone. |

```json
{"id": "task", "type": "repopick", "repos": [{"name": "invoice-app", "pick": true}, "family-site"], "pickAt": "c1",
 "prompt": ["Fix the date format bug", {"text": "Add a test for it.", "at": "c2"}], "sendAt": "c3",
 "captions": ["Code tab.", "Pili ng repo.", "Type the task.", "Send."]}
```

#### `strollerwalk`: a cloud session panel whose steps tick while a dad walks the stroller down a scrolling street

| Field | Meaning |
| --- | --- |
| `steps` | 2 to 4 steps in the cloud panel, up to 22 characters each, ticked one by one. Strings or `{"text", "at"}`. |
| `sky` | Optional label on the street, up to 22 characters (default `☀️ Morning walk`). |
| `home` | Optional label under the house with the shut laptop, up to 18 characters. |
| `chip`, `chipAt` | Optional amber chip, up to 26 characters. |

```json
{"id": "walk", "type": "strollerwalk", "steps": ["Cloning the repo", {"text": "Pushing a branch", "at": "c1"}],
 "home": "💻 Laptop: sarado", "chip": "📱 Phone sa bulsa", "chipAt": "c0+1", "captions": ["Lakad muna.", "Tuloy sa cloud."]}
```

#### `branchcard`: back at the desk, the pushed branch, a Changes row counting up, diff lines, Create PR tapped, chips

| Field | Meaning |
| --- | --- |
| `title` | Optional label above the card, up to 22 characters (default `💻 BACK AT THE DESK`). |
| `branch` | The pushed branch, up to 26 characters. |
| `added`, `removed` | Optional line counts (0 to 9999) shown on the Changes row. |
| `diff` | 1 to 4 diff lines, up to 28 characters, each starting with `+` or `-`. Strings or `{"text", "at"}`. |
| `button`, `tapAt`, `done` | Button label (up to 12, default `Create PR`), when it is tapped, and the chip after (up to 16, default `✓ PR created`). |
| `chips` | Optional 1 to 3 chips under the card, up to 30 characters (the first is amber). Strings or `{"text", "at"}`. |

```json
{"id": "back", "type": "branchcard", "branch": "claude/fix-invoice-date", "added": 24, "removed": 3,
 "diff": ["- return d.toString()", "+ return formatDate(d)"], "tapAt": "c1", "chips": ["💳 Pro, Max, Ultra o Team"],
 "captions": ["May branch na.", "Create PR."]}
```

#### `fridgenote`: result first, a sheet slides onto a fridge door, a magnet thumps, rows tick, a stamp

| Field | Meaning |
| --- | --- |
| `headline` | The hook line, up to 44 characters, `*teal*` / `_coral_` markup; rises word by word. |
| `title` | Optional sheet title, up to 18 characters (default `📌 FOR LOLA`). |
| `rows` | 2 to 4 rows on the sheet, up to 22 characters; each writes in and ticks. Strings or `{"text", "at"}`. |
| `stamp`, `stampAt` | Optional stamp, up to 14 characters (default `READY ✓`, `""` for none), and when it slams on. |
| `chip`, `chipAt` | Optional amber chip under the fridge, up to 26 characters. |

```json
{"id": "hook", "type": "fridgenote", "headline": "Isang page, *para kay Lola.*", "rows": ["Where things are", "Back at 6 PM"],
 "stampAt": "c1", "captions": ["Naka-dikit sa ref.", "Ready na si Lola."]}
```

#### `lolabuzz`: a dad in a meeting, the grandma's messages buzz in on the phone, a missed-call badge counts up

| Field | Meaning |
| --- | --- |
| `name` | Optional caller name, up to 12 characters (default `Lola`). The caller is drawn as a grandma (grey bun, glasses). |
| `where` | Optional badge over the dad, up to 20 characters (default `📅 In a meeting`). |
| `msgs` | 2 to 4 message bubbles, up to 28 characters; each drops in with a buzz. Strings or `{"text", "at"}`. |
| `missed`, `missedAt` | Optional missed-call count (1 to 9, default the number of messages) and when the badge counts up. |
| `chip`, `chipAt` | Optional amber chip under the dad, up to 28 characters. |

```json
{"id": "last", "type": "lolabuzz", "msgs": ["Nasaan ang diapers?", {"text": "Anong oras kayo uuwi?", "at": "c1"}],
 "missed": 3, "missedAt": "c2", "captions": ["Nasa meeting ako.", "Tanong si Lola.", "3 missed calls."]}
```

#### `walkmic`: dictation on a walk through the house, spot cards light up with a pin, the field fills, Send

| Field | Meaning |
| --- | --- |
| `chip` | Optional time chip top left, up to 18 characters (e.g. `🌙 8:30 PM`). |
| `app` | Optional phone header, up to 12 characters (default `Claude`). |
| `spots` | 2 to 4 `{"icon", "name", "at"}` house spots (icon up to 4, name up to 14); each lights up with a pin at its beat. |
| `ask` | 1 to 4 lines of the request in amber, up to 30 characters. Strings or `{"text", "at"}`. |
| `lines` | Optional 0 to 6 more dictated lines, up to 30 characters. |
| `micAt`, `sendAt` | When the mic is tapped (its ring pulses, a rec timer runs) and when the send arrow is tapped. |
| `safe`, `safeAt` | Optional note card right of the phone, up to 24 characters. |

```json
{"id": "dictate", "type": "walkmic", "spots": [{"icon": "🗄️", "name": "Blue drawer", "at": "c1"}, {"icon": "👕", "name": "Top shelf", "at": "c2"}],
 "ask": ["Make a one-page sheet for her"], "lines": ["Diapers: blue drawer."], "micAt": 1, "sendAt": "c2+2",
 "captions": ["Tap the mic.", "Blue drawer.", "Top shelf. Send."]}
```

#### `sitsheet`: the reply as a taped one-page sheet, sections drop in and their rows tick, a note, a screenshot flash

| Field | Meaning |
| --- | --- |
| `tag` | Optional label above the sheet, up to 18 characters (default `CLAUDE · REPLY`). |
| `title` | The sheet title, up to 26 characters. |
| `sections` | 2 or 3 `{"icon", "head", "rows", "at"}`: heading up to 22, icon up to 4, 1 to 3 rows up to 30 characters each. |
| `note`, `noteAt` | Optional white chip under the sheet, up to 32 characters. |
| `shot`, `shotAt` | Optional screenshot: a white flash, then an amber chip, up to 28 characters. |

```json
{"id": "reply", "type": "sitsheet", "title": "For Lola · 8 AM to 6 PM",
 "sections": [{"icon": "📍", "head": "Where things are", "rows": ["Diapers: blue drawer"]}, {"head": "When we're back", "rows": ["6 PM"], "at": "c1"}],
 "note": "✍️ Read it, fix it", "shot": "📸 Screenshot → Lola", "shotAt": "c2", "captions": ["Ayun.", "Inayos.", "Screenshot."]}
```

#### `whovoice`: a question to the viewer, an audio card plays, an answer stamp slams on, chips

| Field | Meaning |
| --- | --- |
| `ask` | The question, up to 30 characters (`*teal*` / `_coral_` markup), rising word by word; the last word wobbles. |
| `file`, `len` | Optional audio card title (up to 20, default `🎬 Video intro`) and length (up to 6, default `0:20`); a playhead sweeps the waveform while a timer runs. |
| `answer`, `answerAt` | Optional stamp, up to 14 characters (default `HINDI AKO`, `""` for none), and when it slams on. |
| `chips` | Optional 1 or 2 chips under the card, up to 28 characters (the first is amber). Strings or `{"text", "at"}`. |

```json
{"id": "hook", "type": "whovoice", "ask": "Sino ang *nagsalita* dito?", "answerAt": "c1",
 "chips": [{"text": "✍️ Script: Claude", "at": "c1+1"}, "🔊 Voice: ElevenLabs"], "captions": ["Sino ang nagsalita?", "Hindi ako."]}
```

#### `napdesk`: a desk with the task on the laptop, the baby girl asleep in a crib, a mic that gets struck out

| Field | Meaning |
| --- | --- |
| `time` | Optional clock chip top left, up to 10 characters (default `7:10 AM`). |
| `task` | The text on the laptop screen, up to 18 characters. |
| `due` | Optional coral chip top right, up to 20 characters; it wiggles. |
| `name` | Optional label under the crib, up to 10 characters. The baby is a girl (a bow); z's float up. |
| `micAt` | When a mic pops up, gets a red slash and a "shh". |
| `chip`, `chipAt` | Optional amber chip, up to 30 characters. |

```json
{"id": "catch", "type": "napdesk", "task": "🎬 Intro voiceover", "due": "⏰ Due: 10 AM", "name": "Kyra 💤", "micAt": "c1",
 "chip": "🎙️ Record? Gising siya.", "chipAt": "c1+2", "captions": ["Due ng 10.", "Tulog si Kyra."]}
```

#### `connplug`: a Connectors card, the search types, a row is picked and Connect tapped, sign-in, a plug snaps in

| Field | Meaning |
| --- | --- |
| `title` | Optional card title, up to 20 characters (default `🔌 Connectors`). |
| `search` | Optional search text, up to 16 characters (default the picked name in lower case). |
| `rows` | 2 to 4 connector names (words only, no logos), up to 16 characters; exactly one is `{"name", "pick": true}`, lit at `pickAt`. |
| `button` | Optional button on the picked row, up to 10 characters (default `Connect`). |
| `signin`, `signinAt` | Optional sign-in pill, up to 26 characters. |
| `from`, `done`, `plugAt` | The left block (up to 10, default `Claude`), the chip after the plug snaps in (up to 16, default `✓ Connected`), and when. |
| `chips` | Optional 0 to 2 chips, up to 30 characters (keep it to one when there is a sign-in pill). Strings or `{"text", "at"}`. |

```json
{"id": "connect", "type": "connplug", "rows": [{"name": "ElevenLabs", "pick": true}, "Notion"], "pickAt": "c0+2",
 "signin": "🔑 Sign in: ElevenLabs", "plugAt": "c1+1", "chips": ["✅ Free plan ng Claude: OK"], "captions": ["Connectors.", "Sign in."]}
```

#### `scriptvoice`: a chat, a connector toggle switches on, the prompt types, the script writes in, a tool card runs, a link

| Field | Meaning |
| --- | --- |
| `toggle`, `toggleAt` | Optional connector row with a switch that turns on, up to 20 characters. |
| `prompt` | 1 to 6 prompt lines, up to 30 characters each, in a user bubble. Strings or `{"text", "at"}`. |
| `script` | 1 to 3 lines of Claude's reply, up to 30 characters, written in as a quote. |
| `tool`, `toolAt` | Optional tool card label, up to 26 characters (default `⚙️ Generating speech`); its waveform bars grow and bounce. |
| `link`, `linkAt` | Optional amber link card, up to 26 characters. |

```json
{"id": "make", "type": "scriptvoice", "toggle": "🔌 ElevenLabs", "toggleAt": 1, "prompt": ["Write a 20-second intro.", "Then voice it."],
 "script": ["“Coffee's hot. Baby's asleep.”"], "tool": "🔊 ElevenLabs · speech", "toolAt": "c2", "link": "🔗 Audio link", "linkAt": "c3",
 "captions": ["Connectors, on.", "Type.", "Script and audio.", "May link."]}
```

#### `hopcut`: the old way's steps hop in along dashed arrows, a red marker strikes them, the new way pops, notes

| Field | Meaning |
| --- | --- |
| `title` | Optional label at the top, up to 24 characters (default `DATI vs NGAYON`). |
| `old` | 2 to 5 step chips, up to 10 characters, on a zigzag. Strings or `{"text", "at"}`. |
| `cutAt` | When the red marker strikes them out (they fade). |
| `new`, `newAt` | The new way as one big card, up to 26 characters. |
| `notes` | Optional 0 to 3 chips under it, up to 32 characters (the first is amber). Strings or `{"text", "at"}`. |

```json
{"id": "why", "type": "hopcut", "old": ["✍️ Sulat", "📋 Copy", "📲 Paste"], "cutAt": "c0+2", "new": "💬 1 chat: script + voice",
 "notes": ["🧩 Connectors = MCP"], "captions": ["Dati.", "Ngayon."]}
```

#### `hotdraft`: watch this, a snappy text types into a message field, a thumb hovers over send, a WAIT stamp

| Field | Meaning |
| --- | --- |
| `headline` | The hook line, up to 44 characters, `*teal*` / `_coral_` markup; rises word by word. |
| `to` | Optional thread name, up to 14 characters (default `Love`). |
| `last` | Optional earlier incoming bubble, up to 24 characters. |
| `draft` | 1 to 3 draft lines (coral), up to 26 characters; each types in. Strings or `{"text", "at"}`. |
| `stamp`, `stampAt` | Optional stamp, up to 12 characters (default `✋ WAIT`, `""` for none), and when it slams on. |
| `chip`, `chipAt` | Optional night chip over the phone, up to 22 characters. |

```json
{"id": "hook", "type": "hotdraft", "headline": "Muntik ko nang i-send *'to.*", "draft": ["Why am I ALWAYS the one", "washing the bottles?!"],
 "stampAt": "c1", "chip": "🌙 11:04 PM", "captions": ["Muntik ko nang i-send.", "Wait."]}
```

#### `sinkstack`: baby bottles drop into a sink with a counter, a wall clock ticks, tired meters drain

| Field | Meaning |
| --- | --- |
| `bottles` | 2 to 8 bottles; they drop in over the first half of the scene and a `🍼 ×N` badge counts them. |
| `clock` | Optional clock label, up to 8 characters (default `11:04 PM`). |
| `meters`, `meterAt` | Optional 1 or 2 `{"name", "level"}` battery meters (name up to 10, level 5 to 60 percent) that drain at `meterAt`. |
| `title` | Optional small label on top, up to 24 characters. |
| `chip`, `chipAt` | Optional amber chip, up to 30 characters. |

```json
{"id": "sink", "type": "sinkstack", "bottles": 6, "meters": [{"name": "Papa", "level": 12}, {"name": "Mama", "level": 10}],
 "meterAt": "c0+1", "chip": "😤 Puyat + text = away", "chipAt": "c1", "captions": ["Pagod kami.", "Six bottles."]}
```

#### `pastecalm`: step chips light up, the ask types into the Claude field, the pasted draft drops in as a quote, Send

| Field | Meaning |
| --- | --- |
| `steps` | Optional 2 or 3 step chips, up to 14 characters, numbered; each lights up at its beat. |
| `app` | Optional phone header, up to 12 characters (default `Claude`). |
| `ask` | 1 to 4 request lines (amber), up to 30 characters; each types in. |
| `paste`, `pasteAt` | 1 to 3 pasted lines (coral quote block with a `📋 Pasted` tag), up to 30 characters, and when they drop in. |
| `sendAt` | When the send arrow is tapped; typing dots follow. |
| `note`, `noteAt` | Optional note card right of the phone, up to 24 characters. |

```json
{"id": "paste", "type": "pastecalm", "steps": ["Copy draft", "Claude app", "Paste + ask"], "ask": ["Rewrite this text calmly:"],
 "paste": ["Why am I ALWAYS the one"], "pasteAt": "c1", "sendAt": "c1+1", "captions": ["Copy.", "Paste, send."]}
```

#### `tonedial`: the old draft is struck out, a tone dial swings from hot to calm, the calm text writes in, a reply

| Field | Meaning |
| --- | --- |
| `tag` | Optional label on top, up to 18 characters (default `CLAUDE · REPLY`). |
| `before`, `dialAt` | The old draft, up to 30 characters (grey bubble), struck out at `dialAt` while the needle swings. |
| `to` | Optional recipient, up to 14 characters (default `Love`). |
| `after` | 2 to 4 lines of the calm message (teal bubble), up to 30 characters. Strings or `{"text", "at"}`. |
| `note`, `noteAt` | Optional white chip, up to 30 characters. |
| `reply`, `replyAt` | Optional reply bubble from `to`, up to 18 characters, with a beating heart. |

```json
{"id": "reply", "type": "tonedial", "tag": "EXAMPLE REPLY", "before": "Why am I ALWAYS the one…", "after": ["Love, I'm running on empty.", "Can we take turns on bottles?"],
 "note": "✍️ My own words, then send", "reply": "Deal, love", "replyAt": "c1", "captions": ["Ayun.", "Deal."]}
```

#### `deskpile`: bold-claim hook, folders drop onto a stack, a calendar badge counts down

| Field | Meaning |
| --- | --- |
| `headline` | Up to 44 characters, rises word by word (`*teal*`, `_coral_`). |
| `folders` | 2 to 4 `{"icon", "name", "at"}` folders (name up to 12, icon up to 4) that drop onto the stack at their beats. |
| `days`, `daysTo`, `unit` | The calendar badge counts from `days` to `daysTo` (whole numbers 1 to 60) and turns coral; `unit` up to 12 characters (default `days left`). |
| `chip`, `chipAt` | Optional amber chip, up to 30 characters. |

```json
{"id": "hook", "type": "deskpile", "headline": "*3 offices.* 1 newborn.", "folders": [{"icon": "📄", "name": "Birth cert"}, {"icon": "💼", "name": "SSS"}],
 "days": 30, "daysTo": 23, "captions": ["Three offices.", "Thirty days."]}
```

#### `micplan`: the mic pulses with rings and a waveform while the dictated lines write in, then the send arrow

| Field | Meaning |
| --- | --- |
| `app` | Optional phone header, up to 12 characters (default `Claude`). |
| `lines` | 2 to 10 dictated lines (English), up to 30 characters. Strings or `{"text", "at"}`. |
| `sendAt` | When the mic turns into the send arrow and is tapped; typing dots follow. |
| `note`, `noteAt` | Optional note card right of the phone, up to 24 characters. |

```json
{"id": "ask", "type": "micplan", "lines": ["Search official government", "sites only."], "sendAt": "c1+2", "note": "🆓 Free plan", "captions": ["Tap the mic.", "Send."]}
```

#### `searchtabs`: web search with sources, a lens glides over site cards that get a check and a citation number

| Field | Meaning |
| --- | --- |
| `tag` | Optional label on top, up to 18 characters (default `🔎 SEARCHING THE WEB`). |
| `query` | Optional search-bar text, up to 30 characters. |
| `sites` | 2 to 4 site domains, up to 20 characters; each gets `✓ official` and a numbered citation bubble at its beat. |
| `note`, `noteAt` | Optional white chip, up to 30 characters. |

```json
{"id": "search", "type": "searchtabs", "query": "official gov.ph sites only", "sites": ["psa.gov.ph", "sss.gov.ph"], "captions": ["Searched the web.", "Sources."]}
```

#### `datetrail`: a dotted trail with a heart that hops from stop to stop (time badge + text card)

| Field | Meaning |
| --- | --- |
| `tag` | Optional label on top, up to 18 characters (default `CLAUDE · PLAN`). |
| `stops` | 2 to 4 `{"time", "text", "at"}` stops: time badge up to 8, text up to 26 characters. The last one sparkles. |
| `note`, `noteAt` | Optional white chip, up to 30 characters. |

```json
{"id": "list", "type": "datetrail", "tag": "EXAMPLE CHECKLIST", "stops": [{"time": "30 days", "text": "Register birth · LCR"}, {"time": "Online", "text": "SSS maternity · My.SSS"}],
 "captions": ["Birth cert.", "SSS."]}
```

#### `qflip`: question or tip cards flip from a coral "?" to their text; one gets a glow and a heart

| Field | Meaning |
| --- | --- |
| `title` | Optional title, up to 24 characters. |
| `cards` | 2 or 3 cards, up to 40 characters. Strings or `{"text", "at"}`; each flips at its beat. |
| `pick`, `pickAt` | Optional index of the card that glows and gets a beating heart. |
| `note`, `noteAt` | Optional amber chip, up to 30 characters. |

```json
{"id": "check", "type": "qflip", "title": "Bago ka pumila 👇", "cards": ["Open every link.", "Call your registrar first."], "pick": 0, "captions": ["Open every link.", "Call first."]}
```

#### `vibelist`: a playlist card (spinning record cover, title, sub), track rows drop in, the top row plays, a stamp

| Field | Meaning |
| --- | --- |
| `title`, `sub` | Playlist title up to 22, optional sub line up to 30 characters (label invented tracks as an example). |
| `rows` | 2 to 5 rows, up to 26 characters. Strings or `{"text", "at"}`. The first one plays (equalizer bars). |
| `stamp`, `stampAt` | Optional coral stamp inside the card, up to 14 characters. |
| `chips` | Optional 0 to 2 chips under the card, up to 30 characters; the first is amber. |

```json
{"id": "hook", "type": "vibelist", "title": "Focus + Kyra's nap", "sub": "Example · from 1 chat message",
 "rows": ["Soft piano · no lyrics", "Lo-fi rain · calm"], "stamp": "1 MESSAGE", "captions": ["Isang message lang."]}
```

#### `shnscroll`: the old way; a phone's grid of playlist tiles scrolls on a loop under a swiping thumb

| Field | Meaning |
| --- | --- |
| `time`, `task` | Optional time chip (up to 10) and coral task chip (up to 22). |
| `tiles` | 3 to 8 tile labels, up to 14 characters. |
| `chip`, `chipAt` | Optional amber chip, up to 30 characters. |

```json
{"id": "before", "type": "shnscroll", "time": "8:40 AM", "task": "🎧 Focus block: 9 AM", "tiles": ["Chill", "Lo-fi", "Piano"],
 "chip": "🤫 Kyra's napping nearby", "captions": ["Scroll nang scroll."]}
```

#### `cablelink`: numbered setup steps tick in; a cable draws between two round nodes, a pulse runs along it

| Field | Meaning |
| --- | --- |
| `steps` | 2 to 4 steps, up to 28 characters. Strings or `{"text", "at"}`. |
| `from`, `to` | Node names, up to 10 characters (default `Claude`, `Spotify`). Words only, no logos. |
| `linkAt`, `done` | When the cable draws; the done badge, up to 16 characters (default `✓ Connected`). |
| `chips` | Optional 0 to 2 chips, up to 32 characters; the first is amber. |

```json
{"id": "connect", "type": "cablelink", "steps": ["claude.ai → Connectors", "Spotify → Connect"], "to": "Spotify",
 "chips": ["✅ Claude Free, Pro, Max"], "captions": ["Connect once."]}
```

#### `vibeprompt`: a chat card; connector toggle, the prompt types in, vibe sliders slide, a tool card spins, an open button

| Field | Meaning |
| --- | --- |
| `toggle`, `toggleAt` | Optional connector pill that switches on, up to 22 characters. |
| `prompt` | 1 to 6 prompt lines, up to 30 characters (English, the exact prompt). |
| `knobs` | Optional 0 to 3 `{"label", "value", "at"}` sliders: label up to 10, value up to 14 characters. |
| `tool`, `toolAt` | Tool card text, up to 30 characters, with a spinning disc. |
| `open`, `openAt` | Optional green button, up to 26 characters, popped then tapped. |

```json
{"id": "make", "type": "vibeprompt", "toggle": "🎧 Spotify", "prompt": ["Make me a Spotify playlist", "for my 9 AM focus block."],
 "knobs": [{"label": "Lyrics", "value": "none"}], "tool": "🎵 Spotify · create_playlist", "open": "▶ Open in Spotify", "captions": ["One message."]}
```

#### `finetags`: the catch; tags swing in on strings from a rail (the first one coral), an amber note

| Field | Meaning |
| --- | --- |
| `title` | Optional title, up to 24 characters. |
| `tags` | 2 to 4 tags, up to 32 characters. Strings or `{"text", "at"}`. |
| `note`, `noteAt` | Optional amber chip, up to 30 characters. |

```json
{"id": "catch", "type": "finetags", "title": "Bago mo i-try 👇", "tags": ["⭐ Vibe playlist = Premium", "👂 Pakinggan muna"],
 "note": "Claude can make mistakes", "captions": ["Premium.", "Pakinggan muna."]}
```

#### `twominds`: a POV hook at night, two parents under a moon, a thought cloud each, shared chips light up x2, a stamp

| Field | Meaning |
| --- | --- |
| `pov` | The POV line after a coral "POV:", up to 26 characters. |
| `left`, `right` | `{"who", "items"}`: the dad (left) and the mom (right, drawn as a woman); `who` up to 10 characters, 2 to 4 `items` up to 14 characters (strings or `{"text", "at"}`). An item both of them hold turns amber and gets an "x2" badge. |
| `stamp`, `stampAt` | Optional stamp, up to 12 characters. |

```json
{"id": "hook", "type": "twominds", "pov": "9 PM. Kyra's asleep.", "left": {"who": "Ako", "items": ["Diapers", "Bath 10 AM"]},
 "right": {"who": "Misis", "items": ["Bottles", "Diapers"]}, "stamp": "SINO?", "stampAt": "c1", "captions": ["POV.", "Sino?"]}
```

#### `twosetup`: set up once in two apps; two cards whose steps tick in, a dashed link with a badge, chips

| Field | Meaning |
| --- | --- |
| `cols` | Exactly 2 `{"head", "steps"}`: `head` up to 18 characters, 1 to 3 `steps` up to 22 characters (strings or `{"text", "at"}`). |
| `badge`, `badgeAt` | Optional badge on the link, up to 20 characters. |
| `chips` | Optional, 0 to 2 chips up to 30 characters (the first amber). |

```json
{"id": "setup", "type": "twosetup", "cols": [{"head": "Todoist (free)", "steps": ["New project: Kyra", "Share → invite misis"]},
 {"head": "Claude", "steps": ["Connectors → Todoist", "Choose Full access"]}], "badge": "Isang beses lang",
 "chips": ["✅ Claude Free and up"], "captions": ["Todoist.", "Claude."]}
```

#### `nightsend`: the one message at night; a dark phone, a connector pill switches on, the prompt types, Send, a tool card ticks

| Field | Meaning |
| --- | --- |
| `time` | Optional time chip, up to 10 characters. |
| `toggle`, `toggleAt` | Optional connector pill that switches on, up to 22 characters. |
| `prompt` | 1 to 7 lines up to 30 characters (strings or `{"text", "at"}`). |
| `sendAt` | Optional: when the send arrow is tapped. |
| `tool`, `toolAt`, `count` | Optional tool card (up to 30 characters) with `count` ticks (1 to 8, default 4) that fill in. |
| `done`, `doneAt` | Optional green chip, up to 22 characters. |

```json
{"id": "send", "type": "nightsend", "time": "9:10 PM", "toggle": "✅ Todoist", "prompt": ["Add to my Kyra project", "in Todoist for tomorrow."],
 "tool": "✅ Todoist · add-tasks", "count": 4, "done": "4 tasks added", "captions": ["Type it.", "Done."]}
```

#### `assignlist`: the result; a task list whose rows drop in with an assignee chip, then a phone rises and a notification slides down

| Field | Meaning |
| --- | --- |
| `title` | Card title, up to 24 characters. |
| `note` | Optional small tag on the title bar (e.g. "Example"), up to 24 characters. |
| `rows` | 2 to 5 `{"time", "text", "who", "at"?}`: time up to 6, task up to 16, assignee up to 6 characters (first name teal-blue, second pink). |
| `ping`, `pingFrom`, `pingAt` | Optional notification on the phone: text up to 30, label up to 18 characters. |

```json
{"id": "result", "type": "assignlist", "title": "Kyra · Tomorrow", "note": "Example",
 "rows": [{"time": "10 AM", "text": "Bath", "who": "Ako"}, {"time": "1 PM", "text": "Buy diapers", "who": "Misis"}],
 "ping": "Assigned to you: Buy diapers", "pingFrom": "🔔 Phone ni misis", "captions": ["Open Todoist.", "Notification."]}
```

#### `nightcheck`: the catch; a clipboard, a magnifier glides onto each check row and its box ticks, an amber note

| Field | Meaning |
| --- | --- |
| `title` | Optional title, up to 24 characters. |
| `checks` | 2 to 4 rows, up to 30 characters (strings or `{"text", "at"}`). |
| `note`, `noteAt` | Optional amber chip, up to 30 characters. |

```json
{"id": "catch", "type": "nightcheck", "title": "Bago matulog 👇", "checks": ["Full access = can add tasks", "Check times and assignee"],
 "note": "Claude can make mistakes", "captions": ["Full access.", "Check."]}
```

#### `mcardq`: a question hook; a blank card with a scribbling pencil, a clock chip crossed out, the card fills in, a stamp

| Field | Meaning |
| --- | --- |
| `ask` | 1 or 2 lines up to 24 characters (strings or `{"text", "at"}`); `*word*` is coral. |
| `card` | The text on the finished card, up to 16 characters (`cardAt`). |
| `clock`, `crossAt` | Optional clock chip up to 12 characters, crossed out at `crossAt`. |
| `stamp`, `stampAt` | Optional stamp, up to 14 characters. |

```json
{"id": "hook", "type": "mcardq", "ask": ["How long did *your*", "monthsary card take?"], "card": "1 month, Kyra!",
 "clock": "30 min?", "stamp": "1 PROMPT", "captions": ["Question.", "One prompt."]}
```

#### `linkonce`: connect once; a browser card whose menu steps pop in as pills, a sign-in sheet whose switch flips on, chips

| Field | Meaning |
| --- | --- |
| `site` | Address bar text, up to 16 characters. |
| `steps` | 3 to 6 menu steps up to 14 characters (strings or `{"text", "at"}`). |
| `signin`, `done`, `signinAt` | Optional sign-in sheet (up to 22 characters) and the label shown when it flips on (up to 18, default "Connected"). |
| `chips` | Optional, 0 to 2 chips up to 28 characters (the first amber). |

```json
{"id": "setup", "type": "linkonce", "site": "claude.ai", "steps": ["Customize", "Connectors", "+", "Canva", "Connect"],
 "signin": "Sign in to Canva", "done": "Connected", "chips": ["✅ Claude Free and up"], "captions": ["Connect.", "Free."]}
```

#### `brewsend`: the one message in the morning; a sunny window, a steaming mug, a phone, the prompt types, a work chip

| Field | Meaning |
| --- | --- |
| `time` | Optional time chip, up to 10 characters. |
| `toggle`, `toggleAt` | Optional connector pill that switches on, up to 20 characters. |
| `prompt` | 1 to 6 lines up to 30 characters (strings or `{"text", "at"}`). |
| `sendAt` | Optional: when Send is tapped. |
| `work`, `workAt` | Optional work chip (up to 26 characters) with three shimmering placeholders. |

```json
{"id": "send", "type": "brewsend", "time": "7:10 AM", "toggle": "✅ Canva", "prompt": ["Make a postcard in Canva:", "Show me a few options."],
 "work": "Canva · making designs", "captions": ["Turn it on.", "Type it."]}
```

#### `optpick`: the result; 2 or 3 design options drop in, a finger taps one, it grows to the middle, a badge and an edit chip

| Field | Meaning |
| --- | --- |
| `title` | Optional title, up to 24 characters. |
| `name`, `sub` | Text on every option card: up to 10 and 14 characters. |
| `options` | 2 or 3 `{"art", "label", "at"?}`: `art` one of 🐰 ⭐ ☁️ 💗 🌙 🌸, label up to 14 characters. |
| `pick`, `pickAt` | The index (from 0) of the option tapped. |
| `badge`, `badgeAt`, `edit`, `editAt` | Optional badge and edit chip, up to 26 characters each. |

```json
{"id": "result", "type": "optpick", "title": "Example designs 👇", "name": "Kyra", "sub": "1st monthsary",
 "options": [{"art": "🐰", "label": "Pink bunny"}, {"art": "⭐", "label": "Cream stars"}], "pick": 0,
 "badge": "✅ Saved in your Canva", "edit": "✏️ Open in Canva → edit", "captions": ["Pick one.", "Edit."]}
```

#### `exportduo`: export; a small card flies into two format tiles with a bouncing download arrow, note strips below

| Field | Meaning |
| --- | --- |
| `title` | Optional title, up to 24 characters. |
| `outs` | Exactly 2 `{"fmt", "use", "at"?}`: format up to 5, use up to 18 characters. |
| `notes` | Optional, 0 to 3 strips up to 30 characters (strings or `{"text", "at"}`; the first amber). |

```json
{"id": "export", "type": "exportduo", "title": "Export it 👇", "outs": [{"fmt": "PNG", "use": "Family group chat"}, {"fmt": "PDF", "use": "Print it"}],
 "notes": ["Uses your Canva AI allowance"], "captions": ["PNG or PDF.", "Allowance."]}
```

#### `printpage`: result first; a printer prints a page whose rows tick in, a dusty blank baby book with a cobweb, a stamp

| Field | Meaning |
| --- | --- |
| `title` | The printed page's title, up to 18 characters. |
| `rows` | 2 to 4 rows up to 22 characters (strings or `{"text", "at"}`), each with a green tick. |
| `book`, `bookAt` | Optional blank book label (up to 14 characters, "0 pages filled" under it); dust puffs at `bookAt`. |
| `stamp`, `stampAt` | Optional stamp, up to 12 characters. |

```json
{"id": "hook", "type": "printpage", "title": "Kyra · Months 1–2", "rows": ["First smile", "First visitor"],
 "book": "Baby Book", "stamp": "1 CHAT", "captions": ["Printed.", "Still blank."]}
```

#### `capswitch`: turn it on; a phone settings screen, path rows light up, a toggle row's switch is tapped on, chips

| Field | Meaning |
| --- | --- |
| `path` | 2 to 4 menu steps up to 14 characters (strings or `{"text", "at"}`). |
| `toggle`, `onAt` | The toggle row label (up to 34 characters, wraps to 2 lines) and when a finger flips it on. |
| `chips` | Optional, 0 to 2 chips up to 32 characters (the first amber). |

```json
{"id": "setup", "type": "capswitch", "path": ["☰ Menu", "Settings", "Capabilities"],
 "toggle": "Code execution and file creation", "chips": ["✅ Free plan, iOS and Android"], "captions": ["Settings.", "Free."]}
```

#### `bookprompt`: the ask at night; a moonlit window, a crib with z's, a phone whose mic pulses, the prompt writes in, a highlighter, Send

| Field | Meaning |
| --- | --- |
| `time` | Optional time chip, up to 10 characters. |
| `micAt` | Optional: when the mic is tapped (it pulses until Send). |
| `prompt` | 2 to 7 lines up to 30 characters (strings or `{"text", "at"}`). |
| `mark`, `markAt` | Optional: one of the prompt lines, swept by a yellow highlighter. |
| `sendAt` | Optional: when Send is tapped. |

```json
{"id": "ask", "type": "bookprompt", "time": "9:40 PM", "prompt": ["Interview me for my baby's", "baby book.", "Ask one question at a time,"],
 "mark": "Ask one question at a time,", "captions": ["Tap the mic.", "Say this.", "Tip."]}
```

#### `qaloop`: the interview; Claude's question bubbles, a mic pulses, the dictated answer lands, progress dots fill, a done chip

| Field | Meaning |
| --- | --- |
| `pairs` | 2 or 3 `{"q", "a", "at"?, "answerAt"?}`: question and answer up to 28 characters each. |
| `total` | Optional number of dots, 2 to 9 (default: the number of pairs); the rest fill at `doneAt`. |
| `done`, `doneAt` | Optional done chip, up to 24 characters. |

```json
{"id": "interview", "type": "qaloop", "total": 5, "pairs": [{"q": "What was her first smile?", "a": "Week six, during my song"},
 {"q": "Who visited her first?", "a": "Lola, with a pink blanket"}], "done": "✅ 5 of 5 answered", "captions": ["Ask.", "Done."]}
```

#### `pdfdrop`: the file; a PDF card drops into the chat, Download is tapped, the page unfolds (sections, a photo box), pills and notes

| Field | Meaning |
| --- | --- |
| `file` | The file name, up to 26 characters. `downloadAt`: when Download is tapped. |
| `title`, `photo` | Optional page title (up to 18) and photo-box label (up to 14, default "photo here"). |
| `sections` | 2 to 4 section headings up to 16 characters (strings or `{"text", "at"}`). |
| `outs` | Optional, 0 to 2 action pills up to 14 characters. |
| `notes` | Optional, 0 to 2 strips up to 30 characters (the first amber). |

```json
{"id": "pdf", "type": "pdfdrop", "file": "kyra-months-1-2.pdf", "title": "Kyra · Months 1–2", "sections": ["First smile", "First visitor"],
 "outs": ["🖨 Print", "📁 Save"], "notes": ["Check names and dates"], "captions": ["Download.", "Check."]}
```

#### `rcptfan`: a bold claim; paper receipts drop into a fan, then fly into a green Excel file tile whose row counter ticks up, a stamp

| Field | Meaning |
| --- | --- |
| `claim` | The claim line, up to 22 characters; the part after `→` is green. |
| `receipts` | 2 to 6 receipt labels up to 12 characters (strings or `{"text", "at"}`). |
| `file`, `fileAt` | The file name under the tile (up to 22) and when the receipts fly into it. |
| `stamp`, `stampAt` | Optional stamp, up to 12 characters. |

```json
{"id": "hook", "type": "rcptfan", "claim": "5 receipts → 1 Excel", "receipts": ["Diapers", "Wipes", "Onesies"],
 "file": "kyra-week.xlsx", "stamp": "FORMULAS ✓", "captions": ["Five receipts.", "Free plan."]}
```

#### `snapstack`: attach the photos; a phone chat, + is tapped, the Camera/Photos/Files menu opens, thumbnails land in the tray with a counter

| Field | Meaning |
| --- | --- |
| `photos` | 2 to 6 thumbnail labels up to 10 characters (strings or `{"text", "at"}`). |
| `pick`, `menuAt` | Optional: the menu item tapped (`Camera`, `Photos` or `Files`, default `Photos`) and when. |
| `chips` | Optional, 0 to 2 chips up to 32 characters below the phone (the first amber). |

```json
{"id": "attach", "type": "snapstack", "photos": ["Diapers", "Wipes", "Onesies"], "chips": ["Up to 20 files per chat"],
 "captions": ["Tap plus, then Photos."]}
```

#### `sheetask`: the prompt types in line by line, a green underline, Send; a why card where one amount changes and the total updates

| Field | Meaning |
| --- | --- |
| `prompt` | 2 to 7 lines up to 32 characters (strings or `{"text", "at"}`). |
| `mark`, `markAt` | Optional: one of the prompt lines, underlined in green. `sendAt`: optional Send tap. |
| `why`, `whyAt` | Optional why card text, up to 32 characters (needs `demo` and `bump`). |
| `label`, `demo`, `bump` | The mini column: label (up to 12), 2 or 3 peso amounts, and the new first amount; the total is summed for you. |

```json
{"id": "ask", "type": "sheetask", "prompt": ["Make an Excel file from these", "receipts."], "mark": "receipts.",
 "why": "Formulas = totals that update", "label": "Baby total", "demo": [899, 189], "bump": 949, "captions": ["Type this.", "Why formulas."]}
```

#### `cellgrid`: an Excel file card, Download, the sheet unrolls row by row, totals land, the first total is tapped and the formula bar shows it

| Field | Meaning |
| --- | --- |
| `file`, `downloadAt` | The file name (up to 24) and when Download is tapped. |
| `rows` | 2 to 5 `{"date", "item", "cat", "amount", "at"?}`: date up to 6, item up to 13, category up to 9, amount whole pesos. |
| `totals` | 1 or 2 `{"label", "cat"?, "formula", "at"?}`: the amount is summed from the rows of `cat` (all rows without it); formula starts with `=`, up to 30. |
| `tapAt` | Optional: when the first total is tapped and its formula shows. |
| `note`, `noteAt` | Optional amber chip, up to 22 characters. |

```json
{"id": "file", "type": "cellgrid", "file": "kyra-week.xlsx",
 "rows": [{"date": "12/14", "item": "Diapers", "cat": "Baby", "amount": 899}, {"date": "12/15", "item": "Onesies", "cat": "Clothes", "amount": 450}],
 "totals": [{"label": "Baby total", "cat": "Baby", "formula": "=SUMIF(D2:D3,\"Baby\",E2:E3)"}], "note": "Sample prices only", "captions": ["Download.", "Tap a total."]}
```

#### `weekloop`: check, then repeat; a receipt beside the sheet rows, a magnifier ticks each row, notes, then a NEXT WEEK ask with attachments and the updated file

| Field | Meaning |
| --- | --- |
| `checks` | 1 to 3 lines up to 18 characters, shown on the receipt and as rows that tick (strings or `{"text", "at"}`). |
| `notes` | Optional, 0 to 2 strips up to 30 characters (the first amber). |
| `tag` | Optional tag, up to 12 characters (default `NEXT WEEK`). |
| `attach`, `ask`, `askAt` | Optional 1 to 3 attachment chips (up to 14) and the message (up to 28). |
| `file2`, `fileAt` | The updated file card, up to 24 characters. |

```json
{"id": "loop", "type": "weekloop", "checks": ["Diapers  ₱899"], "notes": ["Check each amount"], "attach": ["📎 kyra-week"],
 "ask": "Add these to my tracker.", "file2": "kyra-week.xlsx", "captions": ["Check.", "Next week."]}
```

#### `billq`: a question hook; the question on top, bill envelopes pop into a grid while a big counter ticks up, a stamp

| Field | Meaning |
| --- | --- |
| `question` | Up to 30 characters; the last word is coral. |
| `bills` | 3 to 9 envelope labels up to 12 characters (strings or `{"text", "at"}`). |
| `count`, `unit` | The number the counter reaches as the last envelope lands (1 to 99) and its unit (up to 10, default `bills`). |
| `stamp`, `stampAt` | Optional stamp, up to 14 characters. |

```json
{"id": "hook", "type": "billq", "question": "How many bills every month?", "bills": ["Rent", "Meralco", "Water"], "count": 3,
 "stamp": "EVERY MONTH", "captions": ["How many bills do you pay?"]}
```

#### `billprompt`: what a widget is (a mini Home Screen where a live tile pops in), then the prompt types in and is sent; chips

| Field | Meaning |
| --- | --- |
| `explain`, `explainAt` | The explainer line, up to 46 characters (wraps to two lines; the part after `=` is coral) and when the widget tile pops in. |
| `prompt` | 2 to 7 prompt lines up to 34 characters (strings or `{"text", "at"}`). |
| `sendAt` | Optional: when Send is tapped. |
| `chips` | Optional 0 to 2 chips up to 28 characters (the first amber). |

```json
{"id": "ask", "type": "billprompt", "explain": "Widget = a live card on your Home Screen", "prompt": ["Make me a Home Screen widget", "for our monthly bills."],
 "chips": ["Beta · Claude Pro and up"], "captions": ["A widget is a live card.", "Type the prompt."]}
```

#### `boardbuild`: the widget Claude builds; rows sorted by days left, late rows slide to the top in red with a LATE tag, Paid is tapped, an ask bubble

| Field | Meaning |
| --- | --- |
| `title` | The widget header, up to 26 characters. |
| `rows` | 3 to 6 `{"name", "days", "mode", "late"?, "at"?}`: name up to 12, days up to 12, mode `manual` (Paid button) or `auto` (AUTO tag); late rows first. |
| `lateAt` | When the late rows slide up from the bottom. |
| `paid`, `paidAt`, `paidNote` | Optional: a manual row's name whose Paid button is tapped; its days text becomes `paidNote` (up to 14). |
| `ask`, `askAt` | Optional bubble, up to 30 characters; the row names grow after it. |

```json
{"id": "board", "type": "boardbuild", "title": "Bills · 2 due this week",
 "rows": [{"name": "Internet", "days": "1 day late", "mode": "manual", "late": true}, {"name": "Meralco", "days": "1 day", "mode": "manual"}, {"name": "Subs", "days": "13 days", "mode": "auto"}],
 "paid": "Meralco", "paidNote": "next month", "ask": "Bigger text, please", "captions": ["Sorted.", "Tap Paid."]}
```

#### `pinhome`: put it on the Home Screen; a doodle phone beside numbered steps that light up as the finger taps, the Add Widget sheet, the widget lands; an Android strip

| Field | Meaning |
| --- | --- |
| `steps` | 3 to 7 steps up to 18 characters (strings or `{"text", "at"}`); the sheet slides up at the third-from-last step. |
| `widget`, `landAt` | The landed widget's label (up to 12, default `Bills`) and when it lands. |
| `android`, `androidAt` | Optional strip under the steps, up to 40 characters (wraps). |

```json
{"id": "place", "type": "pinhome", "steps": ["Hold Home Screen", "Edit", "Add Widget", "Claude"], "android": "Android: Add to home screen, in the chat",
 "captions": ["On iPhone.", "On Android."]}
```

#### `wgtcatch`: the honest limits; a bell gets slashed beside the line, an alt chip, then fact rows tick in

| Field | Meaning |
| --- | --- |
| `line` | Up to 26 characters (wraps to two lines). |
| `alt`, `altAt` | Optional amber chip after an arrow, up to 30 characters. |
| `facts` | 2 to 4 rows up to 34 characters (strings or `{"text", "at"}`). |

```json
{"id": "catch", "type": "wgtcatch", "line": "A widget, not an alarm", "alt": "For a ping: phone reminders",
 "facts": ["Refreshes about every 15–60 min", "iOS 26.4+ or Android 12+"], "captions": ["One catch.", "Limits."]}
```

#### `guide` (optional on any scene): the parachute cursor, a guide character for episodes without Clawd

An original doodle cursor under an amber and teal parachute (no brand marks), drawn where Clawd used to stand
(design x 830, y 1120). `"motion"` is one of `glide`, `swoop`, `land`, `drift`, `spiral`, `wiggle`, `hop`, `peek`
(each a different entrance and idle); `build.py` refuses an episode whose guide moves the same way twice. Optional
`"at"` (when it comes in) and `"stops"`: 1 to 4 `{"x", "y", "at"}` points (design px, x 0–960, y 250–1200; the guide's
top-left, the cursor tip is 64, 114 px in) it floats down onto, with a click, at each beat.

```json
"guide": {"motion": "land", "at": 0.1, "stops": [{"x": 236, "y": 306, "at": "c0+1.0"}]}
```

#### `soloclick`: a "watch this" cold open, a laptop sheet whose cells a cursor clicks by itself, papa's arms holding a sleeping baby

| Field | Meaning |
| --- | --- |
| `line` | Up to 30 characters on top; the last word is coral. |
| `sheet` | Optional tab name on the laptop sheet, up to 18 characters. |
| `clicks` | 2 to 6 `{"at"}` beats: the cursor zooms to a cell and it lights up amber. |

```json
{"id": "cold", "type": "soloclick", "line": "No hands. Still clicking.", "clicks": [{"at": "c0+0.6"}, {"at": "c0+1.6"}],
 "captions": ["Watch this."]}
```

#### `talkwave`: talk to it; the name pill beside the logo spot, keycaps press, a waveform pulses, words turn into ticked actions

The pill sits at design x 310, y 500, next to the `extLogo` spot of a ChatGPT-feature episode (`.xlogo`, x 196).

| Field | Meaning |
| --- | --- |
| `name` | The pill, up to 18 characters; it wiggles now and then. |
| `keys`, `keysAt` | 1 to 3 keycaps (up to 10 characters) joined by "+", pressed at `keysAt`. |
| `waveAt` | When the voice waveform pill appears and starts pulsing. |
| `words` | 2 to 4 `{"text", "action", "at"}`: the spoken words land as an italic chip, then turn into a teal "action ✓" chip. |

```json
{"id": "talk", "type": "talkwave", "name": "ChatGPT Skydive", "keys": ["control", "space"], "keysAt": "c0+0.2",
 "words": [{"text": "bold the header", "action": "Bold", "at": "c1"}, {"text": "sort by due date", "action": "Sort", "at": "c1+1"}],
 "captions": ["Control plus Space.", "Then talk."]}
```

#### `sheetsnap`: the spreadsheet changes; the header goes bold, rows sort by due date, late cells flash red

| Field | Meaning |
| --- | --- |
| `title` | The sheet tab, up to 22 characters. |
| `rows` | 3 to 5 `{"name", "due", "sort", "late"?}` in their starting order; `sort` numbers the rows 1 to N in due-date order. |
| `boldAt`, `sortAt`, `redAt` | Header goes bold with an amber underline; rows slide into order; late due cells turn red with a LATE tag. |

```json
{"id": "sheet", "type": "sheetsnap", "title": "Client tracker",
 "rows": [{"name": "Client C", "due": "Dec 22", "sort": 3}, {"name": "Client A", "due": "Dec 12", "sort": 1, "late": true},
          {"name": "Client B", "due": "Dec 15", "sort": 2}], "captions": ["Bold, sorted, red."]}
```

#### `calslide`: the calendar; a call block slides to the next day, a new block drops in

Two day columns over fixed 1 PM to 5 PM rows: the call sits on the 3 PM row of the first day and slides to the second
day; the new block spans the 2 PM to 4 PM rows of the first day.

| Field | Meaning |
| --- | --- |
| `days` | Two day labels, up to 10 characters each. |
| `call`, `callTime`, `moveAt` | The call block (up to 14 characters; time up to 8) and when it moves. |
| `block`, `blockTime`, `blockAt` | The new block and when it drops in. |

```json
{"id": "cal", "type": "calslide", "days": ["Today", "Tomorrow"], "call": "Client call", "callTime": "3 PM",
 "block": "Pedia", "blockTime": "2–4 PM", "captions": ["Move the call."]}
```

#### `circlehint`: show me where; a hand-drawn circle loops around a menu item, an arrow and a sticker

| Field | Meaning |
| --- | --- |
| `app` | The window title, up to 18 characters. |
| `menu`, `target` | 3 to 5 menu items (up to 12 characters); `target` is the one that gets circled. |
| `circleAt` | When the circle draws itself (the arrow follows). |
| `sticker`, `stickerAt` | Optional coral sticker that slams on, up to 18 characters. |

```json
{"id": "teach", "type": "circlehint", "app": "New work app", "menu": ["Open", "Share", "Export"], "target": "Export",
 "sticker": "show me where", "captions": ["Show me where.", "It circles it."]}
```

#### `holdup`: it pauses first; a confirm card with a draining ring, a baby hand bumps the trackpad, a toast, keycaps

| Field | Meaning |
| --- | --- |
| `card` | The card's line, up to 18 characters, over a "Paused" chip (a pause, not an approval dialog). |
| `count`, `countAt` | Seconds the ring takes to drain (1 to 9, default 3); the ring shows a pause sign, not a number. |
| `toast`, `toastAt` | The teal toast (up to 20 characters) after the hand bumps the trackpad. |
| `keys`, `keysAt` | Optional 1 to 3 keycaps (up to 6 characters) pressed one after another. |

```json
{"id": "safety", "type": "holdup", "card": "Send message?", "toast": "You're in control", "keys": ["esc", "esc"],
 "captions": ["It pauses first.", "You take over."]}
```

#### `usagejar`: the catch; a jar fills while a mic listens in silence, chips pop in

| Field | Meaning |
| --- | --- |
| `jar` | Label under the jar, up to 16 characters; the amber level rises the whole scene. |
| `mic` | Optional label by the mic, up to 16 characters (default "listening…"). |
| `chips` | 2 to 4 chips up to 26 characters (the first amber). |

```json
{"id": "catch", "type": "usagejar", "jar": "Weekly usage", "chips": ["Mac only", "Silence still counts"],
 "captions": ["One catch."]}
```

#### `askloop`: a POV hook; question bubbles pile up left and right while a "×N" counter ticks, then fly off as one page card lands; a stamp

| Field | Meaning |
| --- | --- |
| `pov` | Up to 30 characters, after a coral "POV:". |
| `asks` | 2 to 5 question bubbles up to 28 characters (strings or `{"text", "at"}`). |
| `page`, `pageAt` | The page card's title (up to 22) and when the bubbles fly off and it lands. |
| `stamp`, `stampAt` | Optional stamp, up to 12 characters. |

```json
{"id": "hook", "type": "askloop", "pov": "Same question, every morning", "asks": ["Anong oras bath ni Kyra?", "Bumili ka na ng diapers?"],
 "page": "Kyra's family page", "stamp": "1 PAGE", "captions": ["Same questions.", "One page."]}
```

#### `nlinkset`: connect once; two app tiles (names in words, no logos), a browser breadcrumb that lights up step by step, a sign-in button, a cable draws across; chips

| Field | Meaning |
| --- | --- |
| `site` | The address bar, up to 20 characters. |
| `from`, `to` | The two tiles' names, up to 10 each (Claude's tile is coral, the other white with a page emoji). |
| `steps` | 3 to 6 menu steps up to 12 characters (strings or `{"text", "at"}`). |
| `allow`, `allowAt` | Optional sign-in button (up to 22) and when it is tapped; it reads "✓ Connected" at `linkAt`. |
| `linkAt` | When the cable draws across the gap. |
| `chips` | Optional 0 to 2 chips up to 28 characters (the first amber). |

```json
{"id": "setup", "type": "nlinkset", "site": "claude.ai", "from": "Claude", "to": "Notion", "steps": ["Customize", "Connectors", "+", "Notion", "Connect"],
 "allow": "Sign in to Notion", "chips": ["✅ Claude Free and up"], "captions": ["Connect once."]}
```

#### `famprompt`: the prompt from the phone; the + sheet slides up and the connector's switch flips on, the prompt types, Send, a work chip with a spinner, a tip strip

| Field | Meaning |
| --- | --- |
| `time` | Optional status-bar time, up to 10 characters. |
| `toggle`, `toggleAt` | The connector's name in the Connectors sheet (up to 12) and when its switch flips on. |
| `prompt` | 2 to 7 prompt lines up to 34 characters (strings or `{"text", "at"}`). |
| `sendAt` | Optional: when Send is tapped. |
| `work`, `workAt` | Optional work chip, up to 26 characters. |
| `tip`, `tipAt` | Optional amber tip at the phone's foot, up to 34 characters. |

```json
{"id": "send", "type": "famprompt", "time": "7:05 AM", "toggle": "Notion", "prompt": ["Make a Notion page called", "'Kyra's family page'."],
 "work": "Notion · creating page", "tip": "No place given? A private page.", "captions": ["Turn it on.", "Type."]}
```

#### `pagebuild`: the page Claude made; a doc card with an icon and title, a schedule table whose rows drop in with name tags, a chores checklist, a badge and a sticky note

| Field | Meaning |
| --- | --- |
| `icon`, `title`, `sample` | Optional emoji, the page title (up to 22) and an optional dashed tag (up to 10, e.g. `Sample`). |
| `tableHead`, `listHead` | Optional section heads, up to 12 (default `Schedule`, `Chores`). |
| `rows` | 2 to 3 `{"time", "task", "who", "at"?}`: time up to 8, task up to 14, who up to 6 (`Papa` teal, `Mama` coral, else amber). |
| `chores` | 2 to 3 `{"text", "who", "at"?}`: text up to 16, who up to 6. |
| `badge`, `badgeAt`, `note`, `noteAt` | Optional green badge and sticky note, up to 22 each. |

```json
{"id": "result", "type": "pagebuild", "icon": "🍼", "title": "Kyra's family page", "sample": "Sample",
 "rows": [{"time": "7:00 AM", "task": "Bath", "who": "Mama"}, {"time": "9:00 AM", "task": "Stroller walk", "who": "Papa"}],
 "chores": [{"text": "Wash bottles", "who": "Papa"}, {"text": "Buy diapers", "who": "Mama"}], "badge": "✅ In your Notion", "note": "Check the times",
 "captions": ["A real page.", "Check it."]}
```

#### `shareedit`: share it; the email types in, the permission flips, Invite; Papa's and Mama's phones (Mama drawn as a woman) tick the same item; ask Claude and a new row lands on both

| Field | Meaning |
| --- | --- |
| `email`, `emailAt` | The invited email, up to 24 characters (use a placeholder). |
| `perm`, `permAt`, `inviteAt` | The permission the pill flips to (up to 12) and when; when Invite is tapped. |
| `chip`, `chipAt` | Optional amber chip, up to 30. |
| `items` | 1 to 3 checklist rows on both phones, up to 16. |
| `tick`, `tickAt` | Optional: one of `items` that Mama ticks; it ticks on Papa's phone too. |
| `ask`, `askAt`, `added`, `addedAt` | Optional ask bubble to Claude (up to 30) and the row it adds to both phones (up to 18; needs `ask`). |

```json
{"id": "share", "type": "shareedit", "email": "misis@email.com", "perm": "Can edit", "items": ["Wash bottles", "Buy diapers"], "tick": "Buy diapers",
 "ask": "Add Friday's pedia visit", "added": "Fri · Pedia visit", "captions": ["Share.", "Guests.", "Ask Claude."]}
```

#### `learnq`: a question hook; the question (last word coral) on top, dusty book spines drop onto a shelf with a dust puff, a moon rises; a stamp

| Field | Meaning |
| --- | --- |
| `q` | The question, up to 30 characters; its last word is coral. |
| `books` | 2 to 4 book spines up to 16 characters (strings or `{"text", "at"}`), written sideways; the first has a cobweb. |
| `stamp`, `stampAt` | Optional stamp, up to 14 characters. |

```json
{"id": "hook", "type": "learnq", "q": "Kailan ka huling natuto?", "books": ["Photography", "Excel", "Guitar"],
 "stamp": "10 MIN A NIGHT", "captions": ["When did you last learn something new?"]}
```

#### `waveicon`: which button; a zoomed message bar (+, mic, sound wave), a crossed label on the mic, a ticked label on the sound wave, a voice picker; chips

| Field | Meaning |
| --- | --- |
| `mic`, `micAt` | The mic's label (up to 26), shown greyed with a ✕. |
| `wave`, `waveAt` | The sound wave's label (up to 26), green with a ✓; the button is tapped and its bars pulse. |
| `pick`, `pickAt` | Optional voice picker line (up to 22) with three voice dots; the first fills. |
| `chips` | 0 to 3 chips up to 26 characters (the first amber). |

```json
{"id": "open", "type": "waveicon", "mic": "Mic = dictation, types", "wave": "Sound wave = talks back", "pick": "Pick a voice",
 "chips": ["✅ Free plan works"], "captions": ["Tap the sound wave, not the mic."]}
```

#### `tutorsay`: the spoken ask; a dad avatar with a voice wave, his words fill a speech bubble line by line, lesson cards deal in, Claude's quiz bubble

| Field | Meaning |
| --- | --- |
| `say` | 2 to 6 lines up to 32 characters (strings or `{"text", "at"}`), the prompt as spoken (English). |
| `ideas`, `ideasAt` | 2 to 3 lesson cards up to 24 characters ("IDEA 1", ...); one lights at a time. |
| `quiz` | Optional quiz bubble from Claude, up to 26 characters. |
| `sample` | Optional dashed tag over the cards, up to 10 characters (e.g. `"Sample"`). |

```json
{"id": "ask", "type": "tutorsay", "say": ["Teach me phone photography", "in ten minutes."], "ideas": ["Face the window light", "Get down to her level"],
 "quiz": "Quiz: where's the light?", "sample": "Sample", "captions": ["One idea at a time."]}
```

#### `hushmode`: quiet mode at night; a dim room (dad, the baby, earphones, moon, stars, z's), a mode switch slides, a hold-to-talk button is pressed, a gear panel

| Field | Meaning |
| --- | --- |
| `from`, `to`, `switchAt` | The two modes (up to 14 each); the knob slides from `from` to `to`. |
| `button`, `holdAt` | The round button's label (up to 16); pressed at `holdAt`, voice bars run while held. |
| `gear`, `gearAt` | Optional 0 to 2 rows up to 12 characters: the first gets voice dots, the second a slider that slides. |

```json
{"id": "hush", "type": "hushmode", "from": "Hands-free", "to": "Push to talk", "button": "Hold to talk", "gear": ["Voice", "Speed"],
 "captions": ["Push-to-talk: hold, speak, release."]}
```

#### `recapflip`: voice to text in the same chat; transcript bubbles, a "same chat" divider, the recap prompt types and sends, then a sticky note with ticked bullets; a chip

| Field | Meaning |
| --- | --- |
| `bubbles` | 2 to 4 transcript bubbles up to 22 characters (yours 🎙 on the right, Claude's on the left). |
| `flipAt` | When the divider and the text box come in. |
| `prompt`, `sendAt` | 2 to 5 lines up to 32 characters typed into the box, then Send. |
| `title` | Optional note title, up to 22 characters (default "Tonight's recap"). |
| `bullets` | 3 to 5 bullets up to 26 characters that tick in. |
| `chip`, `chipAt` | Optional chip under the note, up to 30 characters. |

```json
{"id": "recap", "type": "recapflip", "bubbles": ["Window light", "Yes! Next idea…"], "prompt": ["Recap tonight's lesson", "in five bullets."],
 "title": "Sample recap", "bullets": ["Face the window light", "Shoot at her eye level", "+ 3 quiz questions"], "captions": ["Same chat: recap."]}
```

#### `grabhand`: a funny baby hook; a phone on a video call, a tiny hand rises and lands on it, the phone tips, laughs float up; a bubble and a stamp

| Field | Meaning |
| --- | --- |
| `call` | The call title on the phone, up to 22 characters. |
| `tiles` | 2 to 4 face tiles (names up to 8 characters, strings or `{"text", "at"}`). |
| `grabAt` | When the hand lands on the phone (it rises 0.6 s before); the phone tips, the baby peeks in, laughs float every 1.6 s. |
| `bubble`, `bubbleAt` | Optional amber speech bubble, up to 24 characters. |
| `stamp`, `stampAt` | Optional teal stamp under the phone, up to 18 characters. |

```json
{"id": "hook", "type": "grabhand", "call": "Standup · 9:00 AM", "tiles": ["Me", "Ana", "Jo"], "grabAt": 1.4,
 "bubble": "Kyra joined the call 👶", "stamp": "1 day · 3 tools", "captions": ["Kyra joined the call.", "Three tools."]}
```

#### `dayclock`: a workday on a clock; the hands sweep to each stop, stop cards light up beside it, an optional Code-tab task types in

| Field | Meaning |
| --- | --- |
| `stops` | 2 to 4 `{"time": "7 AM" (up to 6, like "7 AM" or "6:30 PM"), "icon", "tool": up to 18, "line": up to 26, "at"}`. The hands sweep 0.8 s forward to each time, the big time under the clock swaps, the card pops in and lights. |
| `task`, `taskAt` | Optional 2 to 4 lines up to 26 characters, typed into a dark Code-tab card, then a send button. |
| `taskTag` | Optional teal tag on that card, up to 18 characters (default `Code tab`). |

```json
{"id": "day", "type": "dayclock", "stops": [{"time": "7 AM", "icon": "☀️", "tool": "Claude Duet", "line": "Morning brief", "at": "c0"},
 {"time": "6 PM", "icon": "🍳", "tool": "Cloud session", "line": "Code tab, one task", "at": "c1"}],
 "task": ["Fix the date bug.", "Push a branch."], "taskAt": "c1+1.4", "captions": ["Seven a.m.", "Six p.m."]}
```

#### `lidrule`: where it runs; your computer (an open laptop with ON and a plug) vs the cloud (a spinner around a cloud over a laptop whose lid closes); tool chips; a rule strip

| Field | Meaning |
| --- | --- |
| `left`, `right` | `{"title": up to 16, "sub": up to 24, "tools": 1 to 2 chips up to 16}`; left is your computer, right is the cloud. |
| `closeAt` | When the right laptop's lid closes; z's float and "✓ still running" pops while the spinner keeps turning. |
| `rule`, `ruleAt` | Optional coral-bordered strip under the panels, up to 30 characters. |

```json
{"id": "rule", "type": "lidrule", "left": {"title": "Your computer", "sub": "must stay on", "tools": ["Remote Control"]},
 "right": {"title": "The cloud", "sub": "close the laptop", "tools": ["Cloud session"]}, "rule": "Remote Control = computer ON",
 "captions": ["Remote Control runs on your computer.", "Cloud: close the laptop."]}
```

#### `planbadge`: which plan; a ticket card whose rows slide in with plan pills, a crossed tag gets a coral strike, a note strip

| Field | Meaning |
| --- | --- |
| `title` | Optional ticket title, up to 22 characters (default `Which plan?`). |
| `rows` | 2 to 4 `{"tool": up to 16, "plans": up to 26, "at"}`. |
| `cross`, `crossAt` | Optional tag up to 14 characters that gets struck through (e.g. `Free plan`). |
| `note`, `noteAt` | Optional amber strip, up to 32 characters. |

```json
{"id": "plan", "type": "planbadge", "rows": [{"tool": "Remote Control", "plans": "Pro and up", "at": 0.5}, {"tool": "Cloud session", "plans": "Pro and up", "at": 1.0}],
 "cross": "Free plan", "crossAt": "c0+2", "note": "Team: an Owner turns it on", "captions": ["Pro and up.", "Team note."]}
```

#### `reviewgate`: Claude drafts, you review; per gate a draft card, a magnifier rides a filling review bar, the action button is pressed, a green check

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 26 characters (`*teal*`, `_coral_`). |
| `gates` | 2 to 3 `{"from": up to 16 (the draft), "act": up to 14 (the button), "at"}`. |
| `chip`, `chipAt` | Optional amber chip under the gates, up to 30 characters. |

```json
{"id": "review", "type": "reviewgate", "head": "Claude drafts. *I review.*",
 "gates": [{"from": "Reply draft", "act": "Approve", "at": "c0"}, {"from": "New branch", "act": "Create PR", "at": "c1"}],
 "chip": "Check Changes before Create PR", "captions": ["Read, then approve.", "Changes, then Create PR."]}
```

#### `retypestack`: a myth hook; the same message bubble lands night after night beside night labels, the older rows fade, a coral stamp slams across

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 28 characters (`*teal*`, `_coral_`). |
| `msg` | The repeated message in every bubble, up to 30 characters. |
| `nights` | 2 to 4 night labels up to 10 characters (strings or `{"text", "at"}`). |
| `stamp`, `stampAt` | Optional coral stamp across the pile, up to 20 characters; the rows dim. |

```json
{"id": "hook", "type": "retypestack", "head": "Same message, *every night?*", "msg": "2 kami, ₱500, no ampalaya…",
 "nights": ["Night 1", "Night 2", "Night 3"], "stamp": "SAY IT ONCE", "captions": ["Same message?", "Say it once."]}
```

#### `remembernote`: tell Claude once; the prompt types into a message box and sends, a "Claude's memory" notebook writes in each rule with a green check; chips

| Field | Meaning |
| --- | --- |
| `prompt` | 2 to 4 lines up to 34 characters, typed from 0.4 s, then the send button. |
| `topic` | The notebook's topic name, up to 24 characters. |
| `rules` | 3 to 5 `{"icon": up to 4, "text": up to 24, "at"}`; each row writes in for 0.45 s (never before the send). |
| `chips` | Optional 1 to 2 chips up to 26 characters (strings or `{"text", "at"}`). |

```json
{"id": "rules", "type": "remembernote", "prompt": ["Remember this: our kitchen rules.", "2 adults, ₱500 a day."], "topic": "Kitchen rules",
 "rules": [{"icon": "👥", "text": "2 adults"}, {"icon": "💰", "text": "₱500 a day"}, {"icon": "🚫", "text": "No ampalaya"}],
 "chips": ["✅ Free plan"], "captions": ["Remember this.", "Free plan."]}
```

#### `nightask`: every night, one line; a dark new-chat box (moon) where the prompt types and sends, a plan card with meal rows, green check pills, a note strip

| Field | Meaning |
| --- | --- |
| `tag` | Optional tag on the box, up to 14 characters (default `New chat`). |
| `prompt` | 1 to 3 lines up to 30 characters, typed from 0.4 s. |
| `title` | The plan card title, up to 24 characters. |
| `meals` | 2 to 4 `{"meal": up to 10, "dish": up to 22, "at"}`. |
| `checks` | Optional 1 to 3 green pills up to 22 characters (strings or `{"text", "at"}`). |
| `note`, `noteAt` | Optional amber strip, up to 34 characters. |

```json
{"id": "plan", "type": "nightask", "prompt": ["Plan tomorrow's ulam", "and my palengke list."], "title": "Sample plan · tomorrow",
 "meals": [{"meal": "Lunch", "dish": "Tinolang manok"}, {"meal": "Dinner", "dish": "Sinigang na bangus"}],
 "checks": ["✓ No ampalaya"], "note": "Cook chicken and fish all the way", "captions": ["One line.", "Sample plan."]}
```

#### `memtopics`: where memory lives; path pills with arrows, a Topics list, the first topic's card (lines, pencil, Delete), a chat bubble and a strike through one line

| Field | Meaning |
| --- | --- |
| `path` | 2 to 4 pills up to 22 characters (strings or `{"text", "at"}`); the last is teal. |
| `topics` | 2 to 4 topic names up to 18 characters; the first opens at `openAt`. |
| `lines` | 2 to 4 lines up to 24 characters in the topic card; the pencil wiggles at `editAt`. |
| `say`, `sayAt` | Optional amber chat bubble, up to 30 characters. |
| `strike` | Optional index into `lines`, struck through 0.6 s after `sayAt`. |

```json
{"id": "topics", "type": "memtopics", "path": ["Settings", "Your Claude", "Claude's memory"], "topics": ["Kitchen rules", "Family"],
 "lines": ["2 adults", "No ampalaya"], "say": "Forget the ampalaya rule.", "strike": 1, "captions": ["Settings.", "Or tell Claude."]}
```

#### `memoff`: what memory skips and one chat without it; a card of rows with default/never tags, a "+" sheet whose Memory switch flips off, a tip strip

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 28 characters (`*teal*`, `_coral_`). |
| `nots` | 2 to 3 `{"icon": up to 4, "text": up to 24, "tag": up to 10, "at"}`; a tag with "never" is coral. |
| `more` | Optional grey row in the sheet, up to 10 characters (e.g. `More`). |
| `switch`, `sheetAt`, `switchAt` | The switch row label, up to 12 characters; the sheet rises at `sheetAt`, the switch flips off at `switchAt`. |
| `tip`, `tipAt` | Optional amber strip, up to 30 characters. |

```json
{"id": "skip", "type": "memoff", "head": "Memory *skips these*", "nots": [{"icon": "🩺", "text": "Health, like allergies", "tag": "default"},
 {"icon": "🪪", "text": "Gov't ID numbers", "tag": "never"}], "switch": "Memory", "tip": "Before your first message", "captions": ["Skips.", "Memory off."]}
```

#### `tlclaim`: a bold-number hook; a big number counts up over its unit, dictated words drop into a chat box beside a pulsing mic, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 28 characters (`*teal*`, `_coral_`). |
| `from`, `big` | The number counts from `from` (optional, default 0) to `big` (up to 4 characters) at 0.4 s for 1.4 s. |
| `unit` | The label under the number, up to 24 characters. |
| `words` | 2 to 6 dictated words up to 14 characters (strings or `{"text", "at"}`); the mic's rings pulse while they drop. |
| `stamp`, `stampAt` | Optional coral stamp, up to 16 characters. |

```json
{"id": "hook", "type": "tlclaim", "head": "Dictation, *Tagalog na!*", "from": "23", "big": "60", "unit": "dictation languages",
 "words": ["Bibili", "ng", "lampin"], "stamp": "FREE PLAN", "captions": ["Sixty languages.", "Free plan."]}
```

#### `langpick`: set the language; path pills with arrows, a settings card whose highlight glides down to the picked language, a check, a tag, a chip

| Field | Meaning |
| --- | --- |
| `path` | 2 to 4 pills up to 22 characters (strings or `{"text", "at"}`); the last is teal. |
| `under` | Optional small heading on the card, up to 24 characters (default `Language`). |
| `langs`, `pick`, `pickAt` | 3 to 5 rows up to 16 characters; the highlight glides from the first row to `langs[pick]` (not 0) at `pickAt`. |
| `tag` | Optional amber tag on the picked row, up to 8 characters (e.g. `Beta`). |
| `chip`, `chipAt` | Optional amber chip under the card, up to 28 characters. |

```json
{"id": "setup", "type": "langpick", "path": ["Settings", "Voice and dictation", "Language"], "under": "Dictation",
 "langs": ["English", "…", "Tagalog"], "pick": 2, "tag": "Beta", "chip": "Update the app first", "captions": ["Settings.", "Tagalog."]}
```

#### `kyramic`: dictation with the baby on one arm; a forearm cradles a swaddled baby girl with a bow, a REC tag and a pulsing mic, the lines write into the field, a magnifier and a "read first" chip, Send

| Field | Meaning |
| --- | --- |
| `tag` | Optional REC tag text, up to 24 characters (default `Dictation`). |
| `baby` | Optional name tag under the baby, up to 12 characters. |
| `lines` | 2 to 6 dictated lines up to 34 characters, written in from 0.8 s (each min(1.4, 0.05 × length) s). |
| `check`, `checkAt` | Optional amber chip up to 26 characters; a magnifier glides over the text for 1 s at `checkAt`. |
| `sendAt` | When the send arrow pops. |

```json
{"id": "say", "type": "kyramic", "tag": "Dictation · Tagalog", "baby": "Kyra", "lines": ["Gawin mong listahan para bukas:", "bibili ng lampin sa umaga,"],
 "check": "Read it before Send", "captions": ["Tap the mic.", "Read it first."]}
```

#### `hatilist`: the reply as a to-do list split for two; a man's column and a woman's column, rows drop in and tick, a screenshot flash and a share strip

| Field | Meaning |
| --- | --- |
| `title` | The card title, up to 24 characters. |
| `left`, `right` | Column names up to 10 characters (left has a man, right a woman). |
| `rows` | 3 to 6 `{"side": "left" or "right", "time": optional up to 8, "text": up to 18, "at"}`, at most 4 per side. |
| `share`, `shareAt` | Optional strip up to 30 characters, with a white flash over the card. |

```json
{"id": "list", "type": "hatilist", "title": "Bukas · sample reply", "left": "Ako", "right": "Misis",
 "rows": [{"side": "left", "time": "Umaga", "text": "Bumili ng lampin"}, {"side": "right", "text": "Maglaba"}, {"side": "left", "time": "2:00 PM", "text": "Tawag sa kliyente"}],
 "share": "Screenshot → kay misis", "captions": ["Split for two.", "Screenshot."]}
```

#### `micwave`: mic vs sound wave; two cards, a teal mic button and a dark sound-wave button whose bars pulse, green chips, an amber note

| Field | Meaning |
| --- | --- |
| `mic`, `wave` | `{"title": up to 14, "text": up to 32 (wraps), "chip": optional up to 16}`; the wave card comes in at `waveAt` and its bars pulse for 2.4 s. |
| `note`, `noteAt` | Optional amber note under both, up to 32 characters. |

```json
{"id": "icons", "type": "micwave", "mic": {"title": "Mic", "text": "Dictation: you talk, it types", "chip": "✓ Tagalog"},
 "wave": {"title": "Sound wave", "text": "Voice mode: Claude talks back"}, "note": "Not English? Beta. Read first.", "captions": ["Mic.", "Sound wave."]}
```

#### `tabdoc`: result first; a doc card with a swinging parol and a tab strip, each tab lights and its message writes in as a signed quote, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 28 characters (`*teal*`, `_coral_`). |
| `title` | The doc title, up to 24 characters. |
| `tabs` | 2 to 4 `{"name": up to 11, "text": up to 30, "at"}`; at its beat the tab lights teal and the message writes in for 0.7 s, signed with the name. |
| `stamp`, `stampAt` | Optional coral stamp, up to 18 characters. |

```json
{"id": "hook", "type": "tabdoc", "head": "Her first *Christmas* doc", "title": "Kyra's First Christmas",
 "tabs": [{"name": "Lola Nena", "text": "Merry Christmas, apo ko!"}, {"name": "Papa & Mama", "text": "Our best gift is you."}],
 "stamp": "FROM 5 SCREENSHOTS", "captions": ["One doc.", "Free plan."]}
```

#### `gcflood`: a family group chat; messages pop in with faces, spam pushes them out of view, the chat scrolls back, screenshot flashes tick a counter

| Field | Meaning |
| --- | --- |
| `title` | The group name in the header, up to 22 characters. |
| `msgs` | 2 to 4 `{"from": up to 10, "look": "lola", "lolo", "woman" or "man", "text": up to 26, "at"}`. |
| `spam`, `spamAt` | 1 to 4 grey bubbles up to 20 characters; they push the chat up 0.35 s apart from `spamAt`. |
| `backAt` | The chat scrolls back down (0.5 s) and the spam fades. |
| `shots`, `shotAt` | Optional count (1 to 20): up to five white flashes 0.3 s apart tick a "📸 ×N" counter. |
| `chip`, `chipAt` | Optional amber chip under the phone, up to 30 characters (default at `backAt`). |

```json
{"id": "chat", "type": "gcflood", "title": "Pamilya", "msgs": [{"from": "Lola Nena", "look": "lola", "text": "Merry Christmas, apo ko!"},
 {"from": "Tita Joy", "look": "woman", "text": "See you soon, baby girl!"}], "spam": ["Good morning!"], "shots": 5, "captions": ["Messages.", "Screenshot."]}
```

#### `docprompt`: the ask; + opens Camera / Photos / Files, Photos lights, screenshots drop into the tray, the prompt writes in, Send, Claude's question card

| Field | Meaning |
| --- | --- |
| `shots` | How many screenshots (1 to 20); up to five thumbnails drop in from 1.9 s, then "+N". |
| `prompt`, `promptAt` | 2 to 5 lines up to 34 characters, written in from `promptAt` (default 2.6 s). |
| `sendAt` | When the send arrow pops. |
| `asks`, `askAt` | Optional 1 to 3 questions up to 30 characters in a "Claude asks first" card. |

```json
{"id": "ask", "type": "docprompt", "shots": 5, "prompt": ["Make a doc called Kyra's", "First Christmas from these"],
 "asks": ["Keep the emojis?"], "captions": ["+ Photos.", "Make a doc."]}
```

#### `tabfill`: the doc Claude drafts; tabs light in turn and their lines write in, Claude's comment in the margin, a magnifier and a check chip, a where chip

| Field | Meaning |
| --- | --- |
| `title` | The doc title, up to 26 characters. |
| `tabs` | 2 to 4 `{"name": up to 11, "lines": 1 to 2 up to 24, "at"}`. |
| `comment`, `commentAt` | Optional comment bubble from Claude, up to 44 characters. |
| `check`, `checkAt` | Optional amber chip up to 28 characters; a magnifier glides over the text for 1 s. |
| `where`, `whereAt` | Optional teal chip up to 28 characters. |

```json
{"id": "doc", "type": "tabfill", "title": "Kyra's First Christmas", "tabs": [{"name": "Lola Nena", "lines": ["Merry Christmas, apo ko!"]},
 {"name": "Tita Joy", "lines": ["See you soon, baby girl!"]}], "comment": "Add the rest?", "check": "Check vs the screenshot", "captions": ["Tabs.", "Check."]}
```

#### `linkshare`: where you can share; a phone card whose rows tick or cross, a browser card whose Share sheet highlight glides to the pick, a link chip, notes

| Field | Meaning |
| --- | --- |
| `app` | `{"title": up to 16, "rows": 2 to 3 {"text": up to 18, "ok": true/false, "at"}}`; a false row gets a coral cross and a shake. |
| `web`, `pickAt` | `{"title": up to 16, "opts": 2 to 3 up to 22, "pick"}`; Share is tapped and the highlight glides to `opts[pick]` at `pickAt`. |
| `link`, `linkAt` | Optional link chip up to 28 characters. |
| `notes` | Optional 1 to 3 amber chips up to 30 characters (strings or `{"text", "at"}`). |

```json
{"id": "share", "type": "linkshare", "app": {"title": "Claude app", "rows": [{"text": "Edit it", "ok": true}, {"text": "Share settings", "ok": false}]},
 "web": {"title": "Web or desktop", "opts": ["Only you", "Anyone with the link"], "pick": 1}, "link": "Link → family chat", "captions": ["Share.", "View only."]}
```

#### `qwcold`: "watch this" cold open; a laptop beside a forearm cradling a baby girl, a keycap goes down while a listening pill and rings pulse, then the reply writes in, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 26 characters (`*teal*`, `_coral_`). |
| `win`, `to` | The window title (up to 24) and an optional to line (up to 22). |
| `lines` | 1 to 3 reply lines up to 30 characters; they write in from `relAt` + 0.2 s. |
| `key`, `holdAt`, `relAt` | The keycap label (up to 14); it goes down at `holdAt` (1.2 s) and comes up at `relAt` (`holdAt` + 2 s). |
| `baby` | Optional name tag under the baby, up to 12 characters. |
| `stamp`, `stampAt` | Optional coral stamp, up to 18 characters. |

```json
{"id": "hook", "type": "qwcold", "head": "Watch this.", "win": "Re: Logo drafts", "to": "To: Ms. Reyes",
 "lines": ["Hi Ms. Reyes! The logo drafts", "are ready. Talk at 3 PM?"], "key": "Right ⌘", "baby": "Kyra", "stamp": "QUICK WRITE",
 "captions": ["Watch this.", "Quick write."]}
```

#### `qwswitch`: turn it on; settings path pills, a settings card whose toggles slide on at their beats, amber chips

| Field | Meaning |
| --- | --- |
| `path` | 2 to 4 pills up to 16 characters (strings or `{"text", "at"}`); the last is teal. |
| `title` | Optional card title, up to 20 characters (default "Quick write"). |
| `rows` | 1 to 3 `{"text": up to 22, "sub": up to 30 (optional), "at"}`; the toggle slides on at the beat. |
| `chips` | Optional 1 to 3 amber chips up to 32 characters (strings or `{"text", "at"}`). |

```json
{"id": "setup", "type": "qwswitch", "path": ["Settings", "Desktop app", "Quick write"],
 "rows": [{"text": "Dictate anywhere", "sub": "Hold a key, talk, it types"}], "chips": ["macOS 14+ · Windows · Linux X11"],
 "captions": ["Settings.", "Turn it on."]}
```

#### `qwkeyhold`: hold, talk, let go; a pointer clicks a field, a keycap goes down, the spoken words fill a bubble, the take-back is struck out, the clean text types in

| Field | Meaning |
| --- | --- |
| `field` | The field label, up to 22 characters. |
| `said`, `strike` | The spoken line (up to 44, wraps in the bubble) and the part you took back (up to 24, must be inside `said`); a coral strike draws through it at `relAt` + 0.1 s. |
| `out` | The cleaned-up text typed into the field from `relAt` + 0.5 s, up to 30 characters. |
| `keys` | 1 to 2 `{"key": up to 12, "os": up to 16}`; the first goes down at `holdAt` (1.4 s) and up at `relAt` (L × 0.55). |
| `chip`, `chipAt` | Optional amber chip up to 30 characters (default `relAt` + 2.2 s). |

```json
{"id": "hold", "type": "qwkeyhold", "field": "✉️ Reply to Ms. Reyes", "said": "Call me at 2, actually, make it 3 PM.",
 "strike": "2, actually, make it", "out": "Call me at 3 PM.", "keys": [{"key": "Right ⌘", "os": "Mac"}, {"key": "Right Ctrl", "os": "Windows · Linux"}],
 "captions": ["Hold the key.", "Only the fix."]}
```

#### `qwspeak`: the second shortcut; a draft is selected, keycaps go down together, the spoken ask writes into a mic bubble, Claude's preview card writes in, a note

| Field | Meaning |
| --- | --- |
| `doc`, `selAt` | 2 to 3 draft lines up to 30 characters; a teal selection sweeps them for 0.6 s at `selAt` (0.9 s). |
| `keys`, `alt`, `holdAt` | 1 to 3 keycaps up to 12 characters with "+" between, down together at `holdAt` (L × 0.3); `alt` is an optional line up to 40 for the other OS. |
| `ask` | The spoken request, up to 36 characters; it writes in from `holdAt` + 0.3 s and the keys come up after it. |
| `card`, `cardAt` | 1 to 3 preview lines up to 30 characters; the card rises at `cardAt` (L × 0.62). |
| `note`, `noteAt` | Optional amber note up to 32 characters. |

```json
{"id": "speak", "type": "qwspeak", "doc": ["Hi Ms. Reyes, I just wanted to", "tell you the drafts are done"],
 "keys": ["Right ⌘", "Right ⌥"], "alt": "Windows/Linux: Right Ctrl + Right Shift", "ask": "Make this shorter and friendlier.",
 "card": ["Hi Ms. Reyes! Drafts are done."], "note": "You read it. You press Send.", "captions": ["Select, hold, say it.", "You send it."]}
```

#### `qwrules`: the rules; rule cards slide in with a green check or a coral cross, the first icon pulses rings, an Esc keycap

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 26 characters. |
| `rules` | 2 to 4 `{"icon": up to 4, "text": up to 30, "ok": true/false, "at"}`; a false rule gets a coral cross and a shake. |
| `esc`, `escAt` | Optional line next to an Esc keycap, up to 26 characters. |

```json
{"id": "rules", "type": "qwrules", "head": "Tandaan *'to.*", "rules": [{"icon": "🎙️", "text": "Listens only while you hold", "ok": true},
 {"icon": "⌨️", "text": "Terminals, password fields", "ok": false}], "esc": "cancels it", "captions": ["Hold = listening.", "No terminals."]}
```

#### `cpjam`: a bold-claim hook in traffic; a dusk road with a jam of doodle cars, a ticking clock chip, the client's bubble, a "0 typed" chip, a car screen with a Claude tile and voice bars, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 24 characters (`*teal*`, `_coral_`). |
| `clock` | Optional clock chip text, up to 9 characters; its hand turns the whole scene. |
| `client`, `clientAt` | The client's bubble over Papa's car, up to 24 characters (1.6 s). |
| `typed`, `typedAt` | Optional amber chip, up to 12 characters (L × 0.35); it shakes. |
| `screen`, `screenAt` | The name on the car screen's tile, up to 12 characters (L × 0.55); voice bars bounce after it. No real logos. |
| `stamp`, `stampAt` | Optional coral stamp, up to 16 characters (L × 0.8). |

```json
{"id": "hook", "type": "cpjam", "head": "Holiday *traffic.*", "clock": "5:40 PM", "client": "Client: Any update?",
 "typed": "0 typed", "screen": "Claude", "stamp": "STILL WORKING", "captions": ["Stuck in traffic.", "Claude on the car screen."]}
```

#### `cpdash`: what you need; requirement chips pop with "+" between, a greyed info chip, a doodle dashboard with app tiles and a lit gear, a finger taps the named tile, a note

| Field | Meaning |
| --- | --- |
| `needs` | 2 to 4 chips up to 24 characters (strings or `{"text", "at"}`). |
| `no`, `noAt` | Optional greyed dashed info chip up to 26 characters (L × 0.4). |
| `tile`, `gear` | The named app tile (up to 10) and the lit gear letter (P, R, N or D; default P). |
| `dashAt`, `tapAt` | The dashboard rises at `dashAt` (L × 0.6); the finger taps the tile at `tapAt` (`dashAt` + 1.2 s). |
| `note`, `noteAt` | Optional amber note up to 28 characters (`tapAt` + 0.8 s). |

```json
{"id": "setup", "type": "cpdash", "needs": ["📱 iPhone", "✳ Claude app", "🚗 CarPlay"], "no": "Android Auto: not listed",
 "tile": "Claude", "gear": "P", "note": "While parked: open Claude", "captions": ["What you need.", "Official page.", "While parked."]}
```

#### `cpask`: talk it through while driving; a windshield, a steering wheel with both hands on it, voice bars, Papa's lines, the client card, Claude's one short question, a check-first card whose rows tick in

| Field | Meaning |
| --- | --- |
| `said` | 1 to 3 lines up to 34 characters (strings or `{"text", "at"}`); each pops in the same spot and the one before fades. |
| `client`, `clientAt` | Optional client concern, up to 28 characters (L × 0.5). |
| `reply`, `replyAt` | Claude's short question, up to 28 characters; it types in at `replyAt` (L × 0.65). The voice bars stop there. |
| `title`, `rows` | Optional card title (up to 24) and 1 to 3 rows up to 22 characters that tick in (L × 0.75). |

```json
{"id": "ask", "type": "cpask", "said": ["I'm driving, keep answers short.", "One question at a time."],
 "client": "The report page is slow.", "reply": "What changed this week?", "title": "What to check first",
 "rows": ["Recent changes", "Slowest query"], "captions": ["Short answers.", "The concern."]}
```

#### `cpdoc`: Claude makes the doc while you keep talking; the ask, a "still talking" pill, a doc page whose plan rows and draft reply type in with ticks, a plan chip, a grocery card whose items light up as they are read

| Field | Meaning |
| --- | --- |
| `ask` | The spoken ask, up to 28 characters. |
| `title` | The doc title, up to 22 characters. |
| `plan`, `reply` | 2 to 4 action-plan rows and 1 to 2 draft-reply lines, up to 28 characters each (strings or `{"text", "at"}`). |
| `wave` | Optional label of the voice pill, up to 16 characters (default "Still talking"). |
| `chip`, `chipAt` | Optional amber chip, up to 30 characters (L × 0.55). |
| `list` | Optional `{"title": up to 16, "from": up to 14, "items": 2 to 5 up to 12, "at"}`; slides in at `at` (L × 0.7), items light 0.9 s apart. |

```json
{"id": "doc", "type": "cpdoc", "ask": "Make a one-page doc.", "title": "Report page: plan",
 "plan": ["Check this week's changes", "Time the slowest query"], "reply": ["Hi! We're on it. Plan below."],
 "chip": "Pro, Max, Ultra, Team · beta", "list": {"title": "Grocery list", "from": "Google Docs", "items": ["Diapers", "Rice", "Eggs"]},
 "captions": ["Make a doc.", "Keep talking.", "Grocery list."]}
```

#### `cppark`: the rule, then parked; a red light and a phone in a hand behind a no-sign, the law chip; the gear slides to P, the same chat with the doc, a Reviewed tick and a send button; a home card with the baby girl

| Field | Meaning |
| --- | --- |
| `rule`, `law` | The rule beside the no-sign (up to 22) and an optional law chip (up to 28). |
| `parkAt` | When the red light goes out and the gear slides to P (L × 0.45). |
| `chat`, `doc` | The phone card's title (up to 14, default "Same chat") and the doc card in it (up to 22). |
| `check`, `checkAt`, `send` | The Reviewed tick (up to 12; `parkAt` + 2 s) and an optional send button 0.7 s later (up to 12). |
| `home`, `homeAt` | Optional home line (up to 22) on a card with the baby girl and a beating heart (L × 0.8). |

```json
{"id": "parked", "type": "cppark", "rule": "Never hold the phone", "law": "RA 10913 · kahit red light",
 "doc": "Report page: plan", "check": "Reviewed", "send": "Then send", "home": "Pag-uwi: Kyra time",
 "captions": ["The rule.", "Parked.", "Home."]}
```

#### `scamq`: a question hook at night; a dark phone where an invented text drops in, a sleepy thumb drifts toward the link and freezes, the question pops with a bobbing "?", a stamp

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 22 characters (`*teal*`, `_coral_`). |
| `time` | Optional time on the phone, up to 9 characters (default "2:00 AM"). |
| `sender`, `text`, `link` | The invented text: sender (up to 16), message (up to 60), link (up to 24). Use a reserved, non-working domain such as `.example`; never a real courier, bank or logo. |
| `ask`, `askAt` | The question chip, up to 22 characters (L × 0.6); the thumb drifts from 1.7 s until 0.3 s before it. |
| `stamp`, `stampAt` | Optional coral stamp, up to 16 characters (L × 0.82). |

```json
{"id": "hook", "type": "scamq", "head": "Scam ba *'to?*", "time": "2:14 AM", "sender": "PKG-ALERT",
 "text": "Your parcel is on hold. Pay the fee here:", "link": "parcel-fee.example", "ask": "Ita-tap mo ba?",
 "stamp": "WAIT LANG", "captions": ["The text.", "Would you tap it?"]}
```

#### `shotguard`: screenshot, don't tap; a no-sign lands on the link, the side button presses and a flash turns the screen into a screenshot card, black bars cover each detail and tick, a note

| Field | Meaning |
| --- | --- |
| `rule` | The line on top, up to 26 characters (`*teal*`). |
| `text`, `link` | The message (up to 60) and link (up to 24) on the phone. |
| `noAt`, `shotAt` | When the no-sign slams onto the link (1.0 s) and when the flash fires (L × 0.3). |
| `cover` | 2 to 3 details to cover, up to 14 characters each (strings or `{"text", "at"}`; itemAt L × 0.5, 0.35, never before `shotAt` + 0.8); each black bar fills in 0.4 s. |
| `note`, `noteAt` | Optional amber note, up to 30 characters (L × 0.85). |

```json
{"id": "shot", "type": "shotguard", "rule": "*Screenshot.* Huwag i-tap.", "text": "Your parcel is on hold. Pay the fee here:",
 "link": "parcel-fee.example", "cover": ["Name", "Account no.", "Any code"], "note": "Takpan bago i-upload",
 "captions": ["Screenshot.", "Cover the details."]}
```

#### `redask`: send it to Claude; + opens a menu, a finger taps the picked row, the screenshot lands in the composer, the prompt types in line by line, the send arrow pulses, a plan chip

| Field | Meaning |
| --- | --- |
| `menu`, `pick`, `pickAt` | 2 to 4 menu rows (up to 10 each) and the row the finger taps (L × 0.25; it glides there for 0.5 s). |
| `prompt` | 2 to 6 prompt lines, up to 34 characters each (strings or `{"text", "at"}`; itemAt `pickAt` + 0.9, 0.45); each types in min(1.4, 0.045 × length) s. |
| `sendAt` | When the send arrow pulses (L − 0.8). |
| `chip`, `chipAt` | Optional amber chip, up to 26 characters (`pickAt` + 0.6). |

```json
{"id": "ask", "type": "redask", "menu": ["Camera", "Photos", "Files"], "pick": "Photos",
 "prompt": ["I got this text. List the red", "flags you see and explain each", "one. Don't tell me it's safe."],
 "chip": "Claude app · Free plan", "captions": ["Plus, Photos.", "The prompt."]}
```

#### `flagpins`: the reply as red flags; a magnifier glides over the screenshot, numbered pins pop on it beside flag cards, a verify card replaces them, a warning banner strikes a yes/no pill

| Field | Meaning |
| --- | --- |
| `tag` | Optional tag on top, up to 16 characters (default "Sample reply"). |
| `sender`, `text`, `link` | The screenshot card: header (up to 16), message (up to 60), link (up to 24). |
| `flags` | 2 to 4 flags, up to 20 characters each (itemAt 1.0, 0.4); pins land on the text top, text bottom, link and sender, in that order. |
| `verify`, `verifyAt` | 1 to 3 verify rows, up to 30 characters each (itemAt `verifyAt` + 0.5, 0.25); the flags fold away at `verifyAt` (L × 0.5). |
| `warn`, `warnAt` | The warning banner, up to 30 characters (L × 0.78); the strike draws 0.4 s later. |

```json
{"id": "flags", "type": "flagpins", "text": "Your parcel is on hold. Pay the fee here:", "link": "parcel-fee.example",
 "flags": ["Rush: \"on hold\"", "A fee to pay now", "An odd link", "Unknown sender"],
 "verify": ["Open the courier's own app", "Call a number you looked up"], "warn": "Claude can be wrong",
 "captions": ["The flags.", "Verify.", "No verdict."]}
```

#### `antiscam`: where to report; two path cards drop in (question, arrow, answer pill, sub line), a dial box types the number digit by digit and rings pulse, a note

| Field | Meaning |
| --- | --- |
| `paths` | Exactly 2 cards `{"q", "a", "sub", "at"}`: question (up to 30), answer pill (up to 26), optional sub line (up to 30); itemAt 0.3, 0.5. The second card is coral. |
| `dial`, `dialAt` | Up to 4 characters, typed 0.25 s apart (second card + 1.0); rings pulse every 1 s for 3 s after the last digit. |
| `note`, `noteAt` | Optional amber note, up to 32 characters (L × 0.85). |

```json
{"id": "report", "type": "antiscam", "paths": [{"q": "Natanggap lang?", "a": "📲 eReport", "sub": "sa eGovPH app"},
 {"q": "Nagbayad o nagbigay ng info?", "a": "📞 Call 1326", "sub": "National Anti-Scam Hotline"}], "dial": "1326",
 "note": "Official channels lang", "captions": ["Received only.", "Paid or shared details."]}
```

#### `ctrfirst`: a result-first hook; a thick PDF stack riffles its sheets, an arrow pops, a summary card's rows pop in with teal page chips, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 24 characters (`*teal*`, `_coral_`). |
| `doc`, `pages` | The file name under the stack (up to 18) and an optional muted line (up to 12). |
| `rows` | 3 to 4 `{"text", "page", "at"}`: text up to 20, page chip up to 6 (itemAt 1.6, 0.55); the chip pops 0.2 s after its row. |
| `stamp`, `stampAt` | Optional coral stamp, up to 18 characters (L × 0.8). |

The sheets riffle from 0.5 s to 1.4 s (a swish).

```json
{"id": "hook", "type": "ctrfirst", "head": "12 pages, *1 summary*", "doc": "Contract.pdf", "pages": "12 pages",
 "rows": [{"text": "Pay: 30 days", "page": "p. 3"}, {"text": "Due: Jan 15", "page": "p. 5"}, {"text": "Revisions: 2 only", "page": "p. 7"}],
 "stamp": "MAY PAGE NUMBER", "captions": ["The contract.", "The summary."]}
```

#### `pdfpick`: attach the PDF; a finger taps + and a bottom sheet slides up, the picked row is tapped, the PDF card flies into the composer, a note card and a plan chip

| Field | Meaning |
| --- | --- |
| `menu`, `pick`, `pickAt` | 2 to 4 sheet rows (up to 10 each; Camera, Photos and Files get their icons) and the row tapped (L × 0.3; the finger glides there for 0.5 s). |
| `file`, `size` | The file card: name (up to 18) and an optional sub line (up to 12, default "PDF"); it flies in at `pickAt` + 0.45 (a plop). |
| `note`, `noteAt` | Optional note card, 1 to 2 lines up to 18 characters (`pickAt` + 1.2). |
| `chip`, `chipAt` | Optional amber chip, up to 26 characters (`pickAt` + 0.8). |

```json
{"id": "pick", "type": "pdfpick", "menu": ["Camera", "Photos", "Files"], "pick": "Files", "file": "Contract.pdf",
 "size": "12 pages", "note": ["Up to 100 pages:", "text + visuals"], "chip": "Claude app · Free plan", "captions": ["Plus, Files.", "The limit."]}
```

#### `clauseask`: the prompt; a wide composer with the file chip where the prompt types in, checklist tiles flip teal with a tick, send pulses

| Field | Meaning |
| --- | --- |
| `file` | Optional file chip, up to 18 characters (default "Contract.pdf"). |
| `prompt` | 3 to 6 lines, up to 34 characters each (strings or `{"text", "at"}`; itemAt 0.6, 0.6); each types in min(1.4, 0.045 × length) s. |
| `tags` | 3 to 5 `{"icon", "text": up to 12, "at"}` tiles (itemAt 1.2, 0.8); gray until their beat. |
| `sendAt` | When the send arrow pulses (L − 0.6). |

```json
{"id": "ask", "type": "clauseask", "prompt": ["Summarize this contract in plain", "English. List payment terms,", "deadlines, revisions, termination"],
 "tags": [{"icon": "💰", "text": "Payment"}, {"icon": "📅", "text": "Deadlines"}, {"icon": "🔁", "text": "Revisions"}], "captions": ["The prompt.", "Page numbers."]}
```

#### `pagecite`: check the page; a sample-reply card with page chips, a finger taps one chip, the PDF page slides in and a highlighter sweeps the clause, a tip

| Field | Meaning |
| --- | --- |
| `tag` | Optional tag on top, up to 16 characters (default "Sample reply"). |
| `rows` | 2 to 3 `{"text": up to 20, "page": up to 6, "at"}` (itemAt 0.6, 0.35). |
| `open`, `openAt` | The row whose chip is tapped (index, default the last) and when (L × 0.45); the page header reads "Page N" + `of` (optional, up to 14, e.g. "of 12"). |
| `clause` | The highlighted clause on the page, up to 60 characters; the highlighter sweeps at `openAt` + 0.8 (0.6 s). |
| `tip`, `tipAt` | Optional amber tip, up to 30 characters (L × 0.8). |

```json
{"id": "cite", "type": "pagecite", "rows": [{"text": "Pay: 30 days", "page": "p. 3"}, {"text": "Revisions: 2 only", "page": "p. 7"}],
 "open": 1, "of": "of 12", "clause": "Fee covers two rounds of revisions. Extra rounds are billed.", "tip": "Page no. = sa PDF viewer",
 "captions": ["The reply.", "Open page seven.", "The tip."]}
```

#### `askclient`: before you sign; an email card whose questions pop with "?" bullets, Send pulses and a paper plane flies off, warning banners pop

| Field | Meaning |
| --- | --- |
| `head` | The line on top, up to 24 characters. |
| `to` | Optional recipient, up to 16 characters (default "Client"). |
| `qs` | 2 to 3 questions, up to 30 characters each (itemAt 0.7, 0.35). |
| `send`, `sendAt` | Optional button label, up to 12 (default "Send"), and when it pulses (L × 0.45); the plane flies 0.3 s later (a swish). |
| `warns` | 1 to 2 banners, up to 30 characters each (itemAt L × 0.55, 0.3); the second is coral. |

```json
{"id": "client", "type": "askclient", "head": "Bago *pumirma*", "qs": ["What counts as one revision?", "Who owns the source files?"],
 "warns": ["⚠️ Claude can make mistakes", "⚖️ Big contract? Ask a lawyer"], "captions": ["Ask first.", "Careful."]}
```

#### `plkq`: the question hook with the result on screen; a palengke checklist card whose rows pop and tick, a basket, a coral "still missing" pill, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 26 characters (`*teal*`, `_coral_`). |
| `title` | Optional card header, up to 18 (default "Palengke list"). |
| `rows` | 3 to 5 `{"text": up to 16, "done": true/false, "at"}` (itemAt 0.5, 0.4); a done row ticks green 0.25 s later and strikes through, a missing row's box turns coral. |
| `left`, `leftAt` | The coral pill, up to 24 characters (L × 0.55). |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 characters (L × 0.8). |

```json
{"id": "hook", "type": "plkq", "head": "Pauwi na, *walang sitaw?*", "rows": [{"text": "Kangkong", "done": true}, {"text": "Kamatis", "done": true}, {"text": "Sitaw", "done": false}],
 "left": "Kulang pa: sitaw", "stamp": "HANDS-FREE", "captions": ["The question.", "The fix."]}
```

#### `plkwave`: mic vs sound wave; a phone message box with both icons, a finger taps the sound wave and a voice orb grows and pulses, two label cards, a note and a plan chip

| Field | Meaning |
| --- | --- |
| `labels` | Exactly 2 labels up to 26 characters: the mic first (gray, pops at 0.6 s or its `at`), then the sound wave (teal, pops with the tap). |
| `tapAt` | When the finger taps the sound wave icon (L × 0.35); the orb pulses once a second from `tapAt` + 0.6 (a hum). |
| `chip`, `chipAt` | Optional amber chip, up to 26 characters (`tapAt` + 1.0). |
| `note`, `noteAt` | Optional dashed note, up to 48 characters (wraps) (`tapAt` + 1.4). |

```json
{"id": "wave", "type": "plkwave", "labels": ["Mic = dictation (text)", "Sound wave = voice mode"], "chip": "Claude app · Free plan",
 "note": "Tagalog: sa Settings (beta)", "captions": ["The icon.", "Hands-free."]}
```

#### `plkplan`: tonight's plan; a moon tag, a dad speech bubble where the spoken prompt types in, a Claude list card whose items pop in two columns, a sample label

| Field | Meaning |
| --- | --- |
| `tag` | Optional moon tag, up to 14 characters (default "Tonight"). |
| `prompt` | 3 to 5 lines, up to 30 characters each (strings or `{"text", "at"}`; itemAt 0.5, 0.45); each types in min(1.4, 0.045 × length) s. |
| `title` | Optional list card header, up to 18 (default "Your list"). |
| `items` | 4 to 8 `{"icon", "text": up to 14, "at"}` (itemAt L × 0.5, 0.35); the card rises 0.3 s before the first. |
| `sample` | Optional label on the card, up to 16 (default "Sample list"). |

```json
{"id": "plan", "type": "plkplan", "tag": "Mamayang gabi", "prompt": ["Be my palengke checklist for", "sinigang na baboy for two.", "Keep it short."],
 "items": [{"icon": "🍖", "text": "Pork ribs"}, {"icon": "🥬", "text": "Kangkong"}, {"icon": "🍅", "text": "Kamatis"}, {"icon": "🥚", "text": "Eggs"}],
 "captions": ["The prompt.", "The list."]}
```

#### `plkstall`: at the stall; a striped awning over a produce counter and a basket, each pick's speech bubble pops, the item drops into the basket and ticks on the side checklist, Claude's reply, a tip

| Field | Meaning |
| --- | --- |
| `head` | Optional line on top, up to 24 characters. |
| `picks` | 2 to 3 `{"icon", "text": up to 12, "say": up to 20, "at"}` (itemAt 0.6, 0.6); the item falls into the basket at `at` + 0.5 (0.45 s, a plop) and its row ticks at `at` + 0.95. |
| `reply`, `replyAt` | Claude's reply bubble under the checklist, up to 30 characters (L × 0.7). |
| `tip`, `tipAt` | Optional amber tip, up to 28 characters (L × 0.85). |

```json
{"id": "stall", "type": "plkstall", "head": "Sa palengke, *same chat*", "picks": [{"icon": "🥬", "text": "Kangkong", "say": "Kangkong, done."}, {"icon": "🍅", "text": "Kamatis", "say": "Kamatis, done."}],
 "reply": "Got it. 6 left, next: sibuyas.", "tip": "Maingay? Push-to-talk", "captions": ["Each pick.", "The reply."]}
```

#### `plkleft`: before you leave; a Voice/Text switch flips, the question types into the message box, a reply card pops the missing items in coral, warning banners

| Field | Meaning |
| --- | --- |
| `head` | Optional line on top, up to 24 characters. |
| `switchAt` | When the knob slides to Text (0.8); the question types in from `switchAt` + 0.5 for min(1.6, 0.05 × length) s, then send pulses. |
| `ask` | The typed question, up to 28 characters. |
| `title`, `missing` | Optional card header, up to 18 (default "Still missing:"), and 1 to 3 items up to 14 (0.5 s after send, 0.35 s apart, or their `at`). |
| `warns` | 1 to 2 banners up to 30 characters (itemAt L × 0.6, 0.3); the second is coral. |

```json
{"id": "left", "type": "plkleft", "head": "Bago *umuwi*", "ask": "What's still missing?", "missing": ["Sitaw", "Eggs"],
 "warns": ["⚠️ Silipin pa rin ang basket", "🎙️ Voice counts toward usage"], "captions": ["Switch to text.", "Check."]}
```

#### `kpq`: the question hook with the result on screen; a client email card, an arrow, three result tiles that pop, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 26 characters (`*teal*`, `_coral_`). |
| `from`, `subject`, `ask` | The email card: sender up to 14 (default "Client"), subject up to 28, optional quoted line up to 34. |
| `outs` | Exactly 3 `{"icon", "text": up to 14, "at"}` result tiles (itemAt 0.7, 0.35); the third is teal. |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 characters (L × 0.8). |

```json
{"id": "hook", "type": "kpq", "head": "9 PM, *may client pa?*", "subject": "Add online payments?", "ask": "Can you quote by tomorrow?",
 "outs": [{"icon": "📋", "text": "Ask, summed"}, {"icon": "🧩", "text": "2 options"}, {"icon": "📄", "text": "Proposal.docx"}],
 "stamp": "1 CHAT, 3 TOOLS", "captions": ["The question.", "The fix."]}
```

#### `kpconn`: the connector; a Claude chat panel whose + menu opens on Connectors and the app's toggle slides on, a definition card, a wire that draws from Claude to the app, the prompt typed in a speech bubble

| Field | Meaning |
| --- | --- |
| `def` | The definition card text, up to 34 characters (wraps). |
| `app` | Optional app name on the toggle row, up to 12 (default "Gmail"). |
| `toggleAt` | When the toggle slides on (L × 0.3, at least 1.6 s); the wire draws from `toggleAt` + 0.2 for 0.6 s (a scribble). |
| `prompt` | 1 to 3 lines up to 34 characters (itemAt L × 0.5, 0.35); each types in min(1.4, 0.045 × length) s. |

```json
{"id": "conn", "type": "kpconn", "def": "Claude + your apps, like Gmail", "prompt": ["Find my client's latest email", "about payments."],
 "captions": ["The connector.", "The prompt."]}
```

#### `kpplug`: the plugin; a Plugins page card whose Add button turns "Added ✓", a box that shakes open and skill chips that fly out of it, a definition banner

| Field | Meaning |
| --- | --- |
| `name`, `by`, `desc` | The plugin card: name up to 16 (also the search text), optional by-line up to 28 and description up to 30. |
| `skills` | 2 to 4 chips up to 16 characters; each flies out of the box at its `at`, else `addAt` + 0.5 + 0.3 × i (0.4 s, a plop). |
| `addAt` | When Add is pressed (L × 0.4). |
| `def`, `defAt` | The amber definition banner, up to 40 characters (0.5 s). |

```json
{"id": "plug", "type": "kpplug", "name": "Engineering", "by": "Anthropic · Verified", "skills": ["/architecture", "/code-review", "/debug"],
 "def": "Plugin = bundle ng skills (+ connectors)", "captions": ["The plugin.", "Its skills."]}
```

#### `kpslash`: the skill; a definition card, "/" typed into the message box opens a skills menu, the first is picked and the prompt types in, an options card with pros and cons and a sample label

| Field | Meaning |
| --- | --- |
| `def` | The definition card, up to 34 characters (`*teal*`, `_coral_`). |
| `menu`, `slashAt`, `pickAt` | Optional 2 to 3 skill names up to 16 (no slash needed); "/" types at `slashAt` (0.8), the menu pops 0.2 s later and the first item is picked at `pickAt` (L × 0.3), shown in teal after the slash. |
| `prompt` | 1 to 3 lines up to 34 characters (itemAt L × 0.4, 0.3, never before `pickAt` + 0.3); each types in min(1.4, 0.045 × length) s. |
| `title`, `cardAt` | Optional card header up to 24 (default "Options + trade-offs") and when the card rises (L × 0.65). |
| `options` | Exactly 2 `{"name": up to 22, "pro": up to 24, "con": up to 24, "at"}` (default `cardAt` + 0.3 + 0.6 × i). |
| `sample` | Optional label on the card, up to 16 (default "Sample"). |

```json
{"id": "slash", "type": "kpslash", "def": "Skill = *recipe card ni Claude*", "menu": ["architecture", "code-review"], "prompt": ["Add online payments", "to the booking app."],
 "options": [{"name": "Hosted payment page", "pro": "Less code to build", "con": "Less design control"}, {"name": "Payment API in-app", "pro": "Full control of the UX", "con": "More dev and testing"}],
 "captions": ["The skill.", "The options."]}
```

#### `kpdocx`: the Word file; the prompt types into a speech bubble, a DOCX page whose sections fill in one by one, review checks that tick, a settings note

| Field | Meaning |
| --- | --- |
| `prompt` | 1 to 2 lines up to 34 characters (itemAt 0.4, 0.3); each types in min(1.4, 0.045 × length) s. |
| `file` | Optional file name, up to 22 (default "Proposal.docx"). |
| `sections` | 3 to 4 headings up to 18 (itemAt L × 0.4, 0.35); each one's bars fill for 0.5 s (a fill). |
| `checks` | 2 to 3 review checks up to 26 (itemAt L × 0.6, 0.3); each ticks green 0.3 s after it pops. |
| `note`, `noteAt` | Optional dashed settings note, up to 60 characters (wraps) (L × 0.8). |

```json
{"id": "docx", "type": "kpdocx", "prompt": ["Make it a one-page proposal in", "Word. Leave the price blank."], "sections": ["1. Scope", "2. Options A / B", "3. Price: ____"],
 "checks": ["Basahin ang buong doc", "Ikaw ang magse-send"], "note": "Settings › Capabilities: file creation ON", "captions": ["The file.", "Check it."]}
```

#### `pjq`: the question hook with the result on screen; a project card whose files pop in with an instructions row, a Claude quiz bubble, a green answer chip, a moon, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 26 characters (`*teal*`, `_coral_`). |
| `title` | Optional project name, up to 18 (default "My review"). |
| `files` | 2 to 3 file names up to 18 (itemAt 0.4, 0.3); the "Instructions ✓" row follows 0.3 s after the last. |
| `q`, `qAt` | The quiz bubble, up to 44 characters (wraps) (0.9 s). |
| `ok`, `okAt` | Optional green answer chip, up to 22 (L × 0.5); the moon pops 0.2 s later. |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 characters (L × 0.8). |

```json
{"id": "hook", "type": "pjq", "head": "Review, *upload ulit?*", "title": "Excel review", "files": ["Excel-notes.pdf", "Chapter-3.pdf"],
 "q": "Q1 of 5: What does VLOOKUP look for first?", "ok": "Tama! Nasa notes, p. 4", "stamp": "SET UP ONCE", "captions": ["The question.", "The fix."]}
```

#### `pjshelf`: what a project is; a folder whose three slots drop in, a definition banner, a setup path that lights step by step, a plan chip

| Field | Meaning |
| --- | --- |
| `title` | Optional folder tab name, up to 18 (default "Project"). |
| `items` | Exactly 3 `{"icon", "text": up to 14, "at"}` slots (itemAt 0.5, 0.4); each drops in with a bounce (0.45 s, a plop); the third is teal. |
| `def`, `defAt` | The definition banner, up to 40 characters (`*teal*`) (L × 0.45). |
| `steps` | 2 to 4 setup steps up to 16 (itemAt L × 0.55, 0.3), joined by "›"; each lights teal as it lands. |
| `chip`, `chipAt` | Optional amber plan chip, up to 26 (L × 0.35). |

```json
{"id": "shelf", "type": "pjshelf", "title": "Excel review", "items": [{"icon": "📄", "text": "Files"}, {"icon": "📝", "text": "Instructions"}, {"icon": "💬", "text": "Chats"}],
 "def": "Project = *files + instructions*", "steps": ["claude.ai", "Projects", "+ New Project"], "chip": "Free: up to 5 projects", "captions": ["What it is.", "The setup."]}
```

#### `pjrules`: the project instructions; a "Set project instructions" card whose lines type in with a pencil riding along, a save button that turns green, a toast

| Field | Meaning |
| --- | --- |
| `title` | Optional card header, up to 26 (default "Set project instructions"). |
| `lines` | 2 to 5 lines up to 34 characters (itemAt 0.6, 0.6); each types in min(1.4, 0.045 × length) s (keys). |
| `save`, `saveAt` | Optional button text, up to 18 (default "Save instructions"); pressed at L × 0.85, never before the last line ends + 0.3. |
| `toast`, `toastAt` | Optional green toast, up to 36 (0.3 s after the save). |

```json
{"id": "rules", "type": "pjrules", "lines": ["Quiz me from my files.", "5 questions, one at a time."], "toast": "Every chat in this project uses it",
 "captions": ["The instructions.", "Saved."]}
```

#### `pjnight`: every night in the app; a phone where "+ New chat" pulses, the one-line message types in and Claude's reply pops with a sample label, a night card, a check note, a plan chip

| Field | Meaning |
| --- | --- |
| `title`, `time` | Optional project name up to 18 (default "My review") and night-card time up to 10 (default "9:30 PM"). |
| `newAt` | When "+ New chat" pulses (0.9). |
| `msg`, `msgAt` | The message, up to 24; it types at `newAt` + 0.6 for min(1.4, 0.045 × length) s (keys). |
| `reply`, `replyAt`, `sample` | 1 to 3 reply lines up to 24 (L × 0.45, at least `msgAt` + 1); the sample label up to 16 (default "Sample"). |
| `note`, `noteAt` | Optional dashed check note, up to 44 (wraps) (L × 0.65). |
| `chip`, `chipAt` | Optional amber chip, up to 26 (wraps) (L × 0.8). |

```json
{"id": "night", "type": "pjnight", "title": "Excel review", "msg": "Tonight: chapter 3.", "reply": ["Q1 of 5:", "What does VLOOKUP", "look for first?"],
 "note": "I-check sa notes: pwedeng magkamali", "chip": "Claude app o claude.ai", "captions": ["Every night.", "Check it."]}
```

#### `pjcarry`: chats don't see each other; a rule banner, two chat cards split by a wall and a red X, a wrong-answers card whose page flies into the project files tray, an arrow up, a tip

| Field | Meaning |
| --- | --- |
| `rule` | The coral rule banner, up to 34 characters (`*teal*`). |
| `labels`, `wallAt` | Optional 2 chat labels up to 12 (default "Chat 1", "Chat 2"); the wall draws and the X pops and shakes at `wallAt` (0.9). |
| `title`, `wrong`, `listAt` | The wrong-answers card: header up to 20 (default "Mali ko ngayon"), 2 to 3 items up to 20; it rises at `listAt` (L × 0.4). |
| `tray`, `dropAt` | The tray label, up to 24 (default "Project files"); a page flies into it at `dropAt` (L × 0.65, a plop), it glows and the arrow up pops 0.2 s later. |
| `tip`, `tipAt` | Optional dashed tip, up to 44 (`*teal*`) (L × 0.85). |

```json
{"id": "carry", "type": "pjcarry", "rule": "Hindi nagkikita ang *mga chat*", "labels": ["Gabi 1", "Gabi 2"], "wrong": ["VLOOKUP order", "$A$1 references"],
 "tip": "Bukas, *doon ka magsisimula*", "captions": ["The rule.", "The fix."]}
```

#### `tiraq`: the question hook with the result on screen; food icons drop onto a table strip, a menu card whose day rows pop in with a link chip each, a sources chip, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 30 characters (`*teal*`, `_coral_`). |
| `foods` | 3 to 5 food emoji (up to 4 characters each); each drops onto the table strip at 0.2 s + 0.15 s (a plop). |
| `title` | Optional menu card header, up to 20 (default "Ubos-tira menu"). |
| `days` | 2 to 3 day rows up to 26 characters (0.6 s + 0.35 s each, or their own `at`), each with a "🔗 link" chip. |
| `chip`, `chipAt` | Optional sources chip, up to 26 (1.8 s). |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 (L × 0.8). |

```json
{"id": "hook", "type": "tiraq", "head": "Daming tira, *kailan safe?*", "foods": ["🍖", "🍝", "🥘", "🍮"], "days": ["Dec 26 · Lechon paksiw", "Dec 27 · Hamon fried rice"],
 "chip": "Official sources", "stamp": "MAY SOURCES ✓", "captions": ["The question.", "The fix."]}
```

#### `tirasnap`: the photo and the web search switch; a phone viewfinder over the food with a shutter flash, the app path lighting step by step, a toggle that flips on, where the switch is per phone, a note

| Field | Meaning |
| --- | --- |
| `foods` | 3 to 6 food emoji in the viewfinder. |
| `snapAt` | The shutter flash (1.2); a "📷 Photo ✓" badge pops 0.3 s later. |
| `steps` | 2 to 4 app steps up to 14 (itemAt 0.4, 0.35), joined by "›"; each lights teal as it lands. |
| `toggle`, `toggleAt` | The toggle label, up to 16 (default "Web search"); the card pops 0.4 s before and the knob slides teal at `toggleAt` (L × 0.55). |
| `paths`, `pathsAt` | 1 to 2 lines up to 32 (from `toggleAt` + 0.6, 0.5 s apart, or their own `at`). |
| `note`, `noteAt` | Optional dashed note, up to 44 (wraps) (L × 0.85). |

```json
{"id": "snap", "type": "tirasnap", "foods": ["🍖", "🍝", "🥘", "🍮"], "steps": ["Claude app", "+", "Photos"], "toggle": "Web search",
 "paths": ["iPhone: Settings › Capabilities", "Android: + › Web search"], "note": "Walang toggle? Kusa nang nagse-search", "captions": ["The photo.", "The switch."]}
```

#### `tiraask`: the prompt going in; a composer with the attached photo, the prompt lines typing, the send button pulsing, a "searching" pill with a turning magnifier

| Field | Meaning |
| --- | --- |
| `photo`, `foods` | Optional photo label up to 18 (default "leftovers.jpg") and 2 to 4 emoji for the thumbnail. |
| `lines` | 2 to 5 prompt lines up to 36 (itemAt 0.6, 0.6); each types in min(1.4, 0.045 × length) s (keys). |
| `sendAt` | The send pulse (L × 0.8, never before the last line ends + 0.3). |
| `search` | The pill text, up to 30 (default "Searching the web…"); it pops 0.3 s after the send. |

```json
{"id": "ask", "type": "tiraask", "photo": "noche-buena.jpg", "lines": ["Plan 3 days of meals from these", "leftovers, cooked tonight."], "captions": ["The prompt.", "Send."]}
```

#### `tiramenu`: the reply; a Claude card with a sample label whose day rows sweep in with a citation chip each, a source link card a finger taps, a check note

| Field | Meaning |
| --- | --- |
| `days` | 2 to 3 `{"day": up to 8, "dish": up to 20, "at"}` rows (itemAt 0.5, 0.45); the highlight sweeps for 0.45 s (a fill), the "[n]" chip 0.3 s later. |
| `sample` | The sample label, up to 12 (default "Sample"). |
| `link`, `ltitle`, `linkAt`, `tapAt` | The link card: domain up to 30, title up to 30; it pops at `linkAt` (L × 0.55); the finger taps at `tapAt` (`linkAt` + 0.8). |
| `note`, `noteAt` | Optional dashed note, up to 52 (`*teal*`) (L × 0.8). |

```json
{"id": "menu", "type": "tiramenu", "days": [{"day": "Day 1", "dish": "Lechon paksiw"}, {"day": "Day 2", "dish": "Hamon fried rice"}],
 "link": "fsis.usda.gov", "ltitle": "Leftovers and Food Safety", "note": "Pwedeng magkamali si Claude: *source ang final*", "captions": ["The reply.", "Open the link."]}
```

#### `tirarules`: the sourced rules; three tiles whose clock hand sweeps, calendar counts up and thermometer fills, a source chip, a tip banner

| Field | Meaning |
| --- | --- |
| `head` | The head, up to 24 (`*teal*`). |
| `rules` | Exactly 3 `{"kind": "clock" \| "cal" \| "temp", "big": up to 9, "sub": up to 28, "at"}` tiles (itemAt 0.5, 0.7); each animates for 1.2 s (clock ticks, count blips 1 to 4, a fill). |
| `src`, `srcAt` | Optional amber source chip, up to 30 (L × 0.6). |
| `tip`, `tipAt` | Optional coral tip banner, up to 30 (`*teal*`) (L × 0.8). |

```json
{"id": "rules", "type": "tirarules", "head": "Rules ng *USDA*", "rules": [{"kind": "clock", "big": "2 hrs", "sub": "sa ref"}, {"kind": "cal", "big": "3–4 days", "sub": "o i-freeze"},
 {"kind": "temp", "big": "74°C", "sub": "reheat (165°F)"}], "src": "Source: USDA FSIS", "tip": "Kapag duda, *itapon*", "captions": ["Rule one.", "Rules two and three."]}
```

#### `phxq`: the question hook with the result on screen; a night lock screen whose notification cards slide in, a Claude bubble with the one ask, a moon, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 30 characters (`*teal*`, `_coral_`). |
| `time` | Optional lock-screen time, up to 10 (default "9:42"). |
| `cards` | 2 to 3 `{"icon": up to 4, "title": up to 18, "sub": up to 20, "at"}` notification cards (itemAt 0.5, 0.4). |
| `ask`, `askAt` | Optional Claude bubble, up to 44 (wraps) (1.6 s); the moon pops 0.3 s later. |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 (L × 0.8). |

```json
{"id": "hook", "type": "phxq", "head": "Night shift mo *mamaya?*", "cards": [{"icon": "⏰", "title": "1:55 AM", "sub": "Shift ko na"}, {"icon": "📅", "title": "10:00 AM", "sub": "Client call"}],
 "ask": "Set it all from one chat", "stamp": "NAKA-SET ✓", "captions": ["The question.", "The fix."]}
```

#### `phxapps`: which phone apps Claude reaches; a Claude hub, four app tiles whose links draw to it, a plan chip, a permission sheet whose "Allow once" a finger taps

| Field | Meaning |
| --- | --- |
| `title` | Optional hub label, up to 16 (default "Claude app"). |
| `apps` | Exactly 4 `{"icon": up to 4, "name": up to 12, "tag": up to 12, "at"}` tiles (itemAt 0.5, 0.45); each link draws for 0.3 s (a scribble). |
| `chip`, `chipAt` | Optional amber plan chip, up to 24 (L × 0.5). |
| `perm`, `permAt`, `tapAt` | Optional permission sheet title, up to 30 (L × 0.62), with Allow once / Always allow / Don't allow; the finger taps Allow once at `tapAt` (`permAt` + 0.7). |

```json
{"id": "apps", "type": "phxapps", "apps": [{"icon": "⏰", "name": "Clock", "tag": "Android"}, {"icon": "✅", "name": "Reminders", "tag": "iPhone"},
 {"icon": "📅", "name": "Calendar", "tag": "both"}, {"icon": "💬", "name": "Messages", "tag": "both"}], "chip": "All plans, Free ✓", "perm": "Claude wants your calendar",
 "captions": ["The apps.", "The permission."]}
```

#### `phxalarm`: the first ask and the alarm it makes; a composer whose prompt lines type, send, an alarm card whose switch flips on and bell rings, per-phone badges

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 3 prompt lines up to 36 (itemAt 0.5, 0.5); each types in min(1.4, 0.045 × length) s (keys). |
| `sendAt` | Optional send pulse (after the last line + 0.3). |
| `time`, `label`, `alarmAt` | The alarm: time up to 8, label up to 18; the card rises at `alarmAt` (send + 0.5), the switch slides on 0.3 s later and the bell rings for 1.2 s. |
| `paths`, `pathsAt` | Optional 1 to 2 badges up to 34 (wraps) (`alarmAt` + 1.2, 0.6 s apart, or their own `at`). |

```json
{"id": "alarm", "type": "phxalarm", "lines": ["I take the 2 to 6 AM shift.", "Set an alarm for 1:55 AM."], "time": "1:55 AM", "label": "Shift ko na",
 "paths": ["🤖 Android: Clock alarm", "🍎 iPhone: a reminder"], "captions": ["The ask.", "The alarm."]}
```

#### `phxcards`: two more asks in the same chat and their action cards; a calendar event card whose Save turns green, a message draft card whose open button a finger taps, a note

| Field | Meaning |
| --- | --- |
| `event` | `{"ask": up to 52, "date": up to 12, "time": up to 10, "title": up to 16, "at"}`: the ask bubble pops at `at` (0.3), the card 0.4 s later. |
| `saveAt` | Save presses and turns green, "✓ Saved" pops (`event.at` + 1.4). |
| `msg` | `{"ask": up to 52, "app": up to 12, "to": up to 16, "lines": 1 to 3 up to 30, "at"}`: the ask bubble at `at` (L × 0.45), the card 0.4 s later, the lines typing in turn from `at` + 0.7 (keys). |
| `openAt` | The finger taps "Open <app> ↗" (`msg.at` + 1.8). |
| `note`, `noteAt` | Optional dashed note, up to 40 (`*teal*`) (L × 0.85). |

```json
{"id": "cards", "type": "phxcards", "event": {"ask": "Add client call, tomorrow 10 AM", "date": "Tomorrow", "time": "10:00 AM", "title": "Client call"},
 "msg": {"ask": "Draft a WhatsApp to my wife", "app": "WhatsApp", "to": "ikaw ang pipili", "lines": ["Ako sa 2–6 AM shift mamaya."]}, "note": "Ikaw ang *magse-send*",
 "captions": ["The event.", "The message."]}
```

#### `phxtips`: the rules that make it work; three tip tiles that pop in, a settings bar with a turning gear and the permission paths

| Field | Meaning |
| --- | --- |
| `head` | The head, up to 24 (`*teal*`). |
| `tips` | Exactly 3 `{"icon": up to 4, "big": up to 12, "sub": up to 30, "at"}` tiles (itemAt 0.5, 0.6). |
| `paths`, `pathsAt` | Optional 1 to 2 settings lines up to 34; the bar rises 0.3 s before `pathsAt` (L × 0.6), lines 0.5 s apart (or their own `at`). |

```json
{"id": "tips", "type": "phxtips", "head": "Para *gumana*", "tips": [{"icon": "🕐", "big": "AM o PM", "sub": "laging sabihin"}, {"icon": "👀", "big": "I-check", "sub": "bago i-save o i-send"},
 {"icon": "🔒", "big": "Allow once", "sub": "kung ayaw ng always"}], "paths": ["iPhone: Settings › Claude"], "captions": ["Tips.", "Settings."]}
```

#### `bshq`: the question hook with the result on screen; a phone-sized budget sheet whose rows land with their Left value, an over-budget row flashing red, a mini pie, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 30 characters (`*teal*`, `_coral_`). |
| `title`, `tag` | Optional sheet title, up to 22 (default "January baby budget"), and a grey tag, up to 16 (e.g. "Sample · Jan 15"). |
| `rows` | 3 to 4 `{"name": up to 10, "left": up to 8, "over": true/false, "at"}` (itemAt 0.4, 0.25); `over` rows turn red 0.3 s after the last row. |
| `pieAt` | Optional pie pop (last row + 0.5). |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 (L × 0.8). |

```json
{"id": "hook", "type": "bshq", "head": "Ubos na ang *pera?*", "tag": "Sample · Jan 15", "rows": [{"name": "Diapers", "left": "₱450"}, {"name": "Wipes", "left": "₱220"},
 {"name": "Damit", "left": "−₱150", "over": true}], "stamp": "MAY PLANO NA ✓", "captions": ["The question.", "The fix."]}
```

#### `bshask`: the one prompt; a Claude composer whose prompt lines type and send, a sheet artifact card that slides in, plan chips

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 5 prompt lines up to 44 (itemAt 0.5, 0.45); each types in min(1.6, 0.045 × length) s (keys). |
| `sendAt` | Optional send pulse (after the last line + 0.3). |
| `card`, `cardAt` | The sheet card's title, up to 26; it slides in at `cardAt` (send + 0.5) with "Sheet · nasa Artifacts tab". |
| `chips`, `chipsAt` | Optional 1 to 3 chips up to 22 (`cardAt` + 0.8, 0.6 s apart, or their own `at`). |

```json
{"id": "ask", "type": "bshask", "lines": ["Make a sheet for our January baby budget.", "Budget, Spent, Left. Red if over."], "card": "January baby budget",
 "chips": ["🆓 Free plan ✓", "📱 iPhone + Android"], "captions": ["The prompt.", "The feature."]}
```

#### `bshgrid`: the sheet Claude builds; rows land with a teal outline, the formula types into the fx bar, over-budget Left cells turn red with a rule tag, a pie chart draws slice by slice

| Field | Meaning |
| --- | --- |
| `title`, `tag` | Optional sheet title, up to 22, and tag, up to 16. |
| `cols` | Exactly 3 value column names up to 7 (after "Category"). |
| `rows` | 3 to 4 `{"name": up to 9, "budget", "spent", "left": up to 7 each, "over": true/false, "at"}` (itemAt 0.5, 0.35). |
| `formula`, `formulaAt` | Optional fx-bar formula, up to 14 (L × 0.45; keys); the Left cells outline 0.6 s later. |
| `rule`, `ruleAt` | Optional rule tag, up to 26; `over` cells turn red at `ruleAt` (L × 0.62). |
| `pieAt` | The pie pops (L × 0.75) and its slices draw 0.25 s each (a scribble). |

```json
{"id": "grid", "type": "bshgrid", "cols": ["Budget", "Spent", "Left"], "rows": [{"name": "Diapers", "budget": "₱2,000", "spent": "₱1,550", "left": "₱450"},
 {"name": "Wipes", "budget": "₱600", "spent": "₱380", "left": "₱220"}, {"name": "Damit", "budget": "₱1,000", "spent": "₱1,150", "left": "−₱150", "over": true}],
 "formula": "=B2-C2", "rule": "Red kapag over budget", "captions": ["The formula.", "The rule."]}
```

#### `bshnight`: the nightly line; a night window, a chat bubble whose ask types, the sheet row whose Spent and Left swap with teal outlines, an "updated" card whose Undo a finger points at

| Field | Meaning |
| --- | --- |
| `time` | Optional window time, up to 10 (default "9:40 PM"). |
| `ask`, `askAt` | The ask, up to 34; the bubble pops at `askAt` (0.5) and the ask types 0.3 s later (keys). |
| `row` | `{"name": up to 9, "spent", "spentTo", "left", "leftTo": up to 7}`; the row rises at `rowAt` (ask end + 0.3), the cells swap at `editAt` (row + 0.8). |
| `card`, `cardAt`, `undoAt` | Optional card text, up to 26 (edit + 0.8); the finger points at Undo at `undoAt` (card + 1.2). |
| `note`, `noteAt` | Optional dashed note, up to 34 (L × 0.8). |

```json
{"id": "night", "type": "bshnight", "ask": "Add 450 to Diapers spent.", "row": {"name": "Diapers", "spent": "₱1,550", "spentTo": "₱2,000", "left": "₱450", "leftTo": "₱0"},
 "card": "Updated: Diapers", "captions": ["The line.", "The outline and Undo."]}
```

#### `bshtips`: where to find, share and export it; three tip cards that flip in, an amber warning strip

| Field | Meaning |
| --- | --- |
| `head` | The head, up to 24 (`*teal*`). |
| `tips` | Exactly 3 `{"icon": up to 4, "big": up to 12, "sub": up to 34, "at"}` cards (itemAt 0.5, 0.6). |
| `warn`, `warnAt` | Optional warning strip, up to 44 (L × 0.7). |

```json
{"id": "tips", "type": "bshtips", "head": "Para *sulit*", "tips": [{"icon": "📂", "big": "Artifacts", "sub": "nandoon ang sheet"}, {"icon": "🔗", "big": "Share link", "sub": "view only"},
 {"icon": "⬇️", "big": ".xlsx / CSV", "sub": "i-export sa web o desktop"}], "warn": "Sample amounts lang", "captions": ["Where.", "Export."]}
```

#### `acdq`: the question hook with the result on screen; a night-class card whose lesson rows slide in, then each round check fills teal while a progress bar fills, a timer chip, a stamp

| Field | Meaning |
| --- | --- |
| `head` | Up to 30 characters (`*teal*`). |
| `box`, `tag` | The card's moon header, up to 26 (default "Claude Academy"); an optional tag, up to 10. |
| `rows` | 2 to 3 lesson rows up to 24 (itemAt 0.5, 0.3). |
| `markAt` | The checks fill one after another, 0.4 s apart, from `markAt` (L × 0.45) while the bar fills (fill). |
| `chip` | Optional timer chip, up to 14, 0.3 s after the last row. |
| `stamp`, `stampAt` | Optional stamp, up to 18 (L × 0.8). |

```json
{"id": "hook", "type": "acdq", "head": "Matuto ng AI, *10 min* lang?", "box": "10 PM · Claude Academy", "tag": "Sample",
 "rows": ["Part 1 · basahin", "Isang tanong ✍️", "Part 2 · next"], "chip": "10 min a night", "stamp": "FREE CLASS ✓",
 "captions": ["The question.", "The fix."]}
```

#### `acdadd`: the one-time add; a browser card whose search box types the query, a plugin tile pops, the finger taps Add and it turns into Added ✓, chips pop

| Field | Meaning |
| --- | --- |
| `url` | The browser bar, up to 26 (default "claude.ai › Plugins"). |
| `query`, `queryAt` | The search text, up to 20, typed at `queryAt` (0.5; keys). |
| `name`, `by`, `tileAt` | The plugin tile's name, up to 18, and maker line, up to 22, popping at `tileAt` (query end + 0.5). |
| `btn`, `done`, `addAt` | The button, up to 8 (default "Add"), tapped at `addAt` (L × 0.5), becomes `done`, up to 12 (default "Added ✓"). |
| `chips` | 0 to 3 chips up to 16 (add + 0.6, 0.5 s apart, or their own `at`). |

```json
{"id": "add", "type": "acdadd", "query": "Claude Academy", "name": "Claude Academy", "by": "Anthropic · Verified",
 "chips": ["Free plan ✓", "Walang sign-in"], "captions": ["Add it once.", "Free."]}
```

#### `acdask`: the prompt, then the course; a composer types and sends, a course card's lessons land, the finger taps the link chip

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 6 prompt lines up to 30 (itemAt 0.5, 0.45; keys); send pops 0.3 s after the last. |
| `listAt`, `title`, `tag` | The course card replaces the composer at `listAt` (send + 0.8); its title, up to 24 (default "Beginner course"); an optional tag, up to 10. |
| `lessons` | 2 to 3 lesson rows up to 24 (listAt + 0.4, 0.5 s apart). |
| `link`, `linkAt` | The link chip, up to 26 (default "academy.claude.com"), tapped at `linkAt` (L × 0.85). |

```json
{"id": "ask", "type": "acdask", "lines": ["Find a beginner course", "in Claude Academy."], "lessons": ["Lesson 1", "Lesson 2"],
 "captions": ["The prompt.", "The course."]}
```

#### `acdstep`: one part at a time; a lesson chat whose turns pop in (yours type), a progress pill that flips to the next part, a link card

| Field | Meaning |
| --- | --- |
| `turns` | 3 to 5 `{"who": "claude" or "me", "text": up to 34, "at"}` (itemAt 0.4, 0.75); "me" turns type 0.25 s after they pop (keys). |
| `prog`, `progAt`, `tag` | 1 to 2 pill labels up to 14; the pill flips to the second at `progAt` (L × 0.85); an optional tag, up to 10. |
| `link`, `linkSub`, `linkAt` | Optional link card, up to 26, with a line up to 30, at `linkAt` (L × 0.6). |

```json
{"id": "step", "type": "acdstep", "prog": ["Part 1 of 3", "Part 2 of 3"],
 "turns": [{"who": "claude", "text": "Part 1: give Claude context."}, {"who": "claude", "text": "Question: why?"}, {"who": "me", "text": "So it knows!"}],
 "captions": ["One part.", "The link."]}
```

#### `acdtips`: three binder cards that slide in from the left on a ring binder, each with a colored index tab, an amber warning strip

| Field | Meaning |
| --- | --- |
| `head` | Up to 24 characters (`*teal*`). |
| `tips` | Exactly 3 `{"icon": up to 4, "big": up to 12, "sub": up to 28, "at"}` (itemAt 0.5, 0.6). |
| `warn`, `warnAt` | Optional amber strip, up to 44 (L × 0.8). |

```json
{"id": "tips", "type": "acdtips", "head": "Tatlong *paalala*", "tips": [{"icon": "🔤", "big": "English", "sub": "ang content"},
 {"icon": "📊", "big": "Usage", "sub": "counted ang tanong"}, {"icon": "🎓", "big": "Certificate", "sub": "sa site"}], "captions": ["Tips.", "More."]}
```

#### `ulmq`: the question hook with the result on screen; a phone-app card whose ingredient buttons slide in, then each fills teal and gets its check, a result banner, a chip, a stamp

| Field | Meaning |
| --- | --- |
| `head` | Up to 30 characters (`*teal*`). |
| `box`, `tag` | The card's pan header, up to 22 (default "Ulam bukas?"); an optional tag, up to 10. |
| `rows` | 2 to 3 ingredient buttons up to 20 (itemAt 0.4, 0.2). |
| `markAt` | The buttons fill and check one after another, 0.3 s apart, from `markAt` (1.2). |
| `result` | The result banner, up to 24, 0.2 s after the last check. |
| `chip` | Optional chip, up to 16, 0.3 s after the banner. |
| `stamp`, `stampAt` | Optional stamp, up to 18 (L × 0.8). |

```json
{"id": "hook", "type": "ulmq", "head": "Ano'ng *ulam bukas?*", "rows": ["🍗 Manok", "🫛 Sitaw", "🥚 Itlog"],
 "result": "🍳 Kaya: Adobong manok", "stamp": "FREE PLAN ✓", "captions": ["The question.", "The fix."]}
```

#### `ulmset`: the one setting; a settings card with one row whose switch the finger flips on, chips pop

| Field | Meaning |
| --- | --- |
| `url` | The browser bar, up to 28 (default "claude.ai › Settings"). |
| `sect` | The section title, up to 20 (default "Capabilities"). |
| `name`, `sub` | The setting's name, up to 22, and its line, up to 30. |
| `onAt` | The finger flips the switch at `onAt` (L × 0.5, at least 0.8). |
| `chips` | 0 to 3 chips up to 18 (on + 0.6, 0.5 s apart, or their own `at`). |

```json
{"id": "set", "type": "ulmset", "name": "Create and edit files", "sub": "para makagawa ng artifact",
 "chips": ["Free plan ✓", "Phone browser ✓"], "captions": ["Open settings.", "Turn it on."]}
```

#### `ulmask`: the prompt, then the artifact; a composer types and sends, an artifact panel slides in with a mini app whose buttons pop in a grid, a note strip

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 6 prompt lines up to 30 (itemAt 0.5, 0.45; keys); send pops 0.3 s after the last. |
| `artAt`, `title`, `tag` | The artifact panel replaces the composer at `artAt` (send + 0.8); its title, up to 20 (default "Ulam bukas?"); an optional tag, up to 10. |
| `rows` | 2 to 4 app buttons up to 12 (artAt + 0.5, 0.35 s apart), two columns. |
| `note`, `noteAt` | Optional note strip, up to 30 (after the last button + 0.5). |

```json
{"id": "ask", "type": "ulmask", "lines": ["Make me a small tool:", "I tap what's in our ref."], "rows": ["🍗 Manok", "🫛 Sitaw"],
 "note": "Bumubukas sa tabi ng chat", "captions": ["The prompt.", "The artifact."]}
```

#### `ulmtool`: using the tool; a phone frame whose ingredient buttons the finger taps in turn, then a result panel with what you can cook and what to buy

| Field | Meaning |
| --- | --- |
| `title`, `tag` | The app header, up to 20 (default "Ulam bukas?"); an optional tag, up to 10. |
| `items` | 3 to 6 ingredient buttons up to 10, three columns, each tapped at its beat (itemAt 0.6, 0.35). |
| `resAt` | The result panel rises at `resAt` (after the last tap + 0.6). |
| `okHead`, `ok` | The "can cook" head, up to 16 (default "Kaya bukas"), and 1 to 3 rows up to 22, 0.35 s apart. |
| `buyHead`, `buy` | The "to buy" head, up to 16 (default "Bibilhin"), and 0 to 2 rows up to 22. |

```json
{"id": "tool", "type": "ulmtool", "items": ["🍗 Manok", "🫛 Sitaw", "🥚 Itlog"], "ok": ["Adobong manok"], "buy": ["Bawang"],
 "captions": ["Tap.", "Result."]}
```

#### `ulmtips`: three notes that drop onto a fridge door, each pinned by a round magnet, an amber warning strip

| Field | Meaning |
| --- | --- |
| `head` | Up to 24 characters (`*teal*`). |
| `tips` | Exactly 3 `{"icon": up to 4, "big": up to 12, "sub": up to 24, "at"}` (itemAt 0.5, 0.6). |
| `warn`, `warnAt` | Optional amber strip, up to 44 (L × 0.8). |

```json
{"id": "tips", "type": "ulmtips", "head": "Tatlong *paalala*", "tips": [{"icon": "🧊", "big": "Thaw sa ref", "sub": "hindi sa counter"},
 {"icon": "🔁", "big": "Balikan", "sub": "claude.ai/artifacts"}, {"icon": "🆓", "big": "Free plan", "sub": "walang save"}], "captions": ["Tips.", "More."]}
```

#### `inbq`: the question hook with the result on screen; an inbox card whose client rows slide in with unread dots, then each gets a green reply mark, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 30 characters (`*teal*`, `_coral_`). |
| `box`, `tag` | The card title, up to 18 (default "Inbox"); an optional tag, up to 10 (e.g. "Sample"). |
| `rows` | 2 to 3 `{"who": up to 18, "what": up to 20, "at"}` rows (itemAt 0.5, 0.3); the avatar shows who's first letter. |
| `mark`, `markAt` | Optional reply mark, up to 12; from `markAt` (L × 0.5) each row in turn, 0.35 s apart, loses its dot and gets the mark. |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 (L × 0.8). |

```json
{"id": "hook", "type": "inbq", "head": "May client pang *naghihintay?*", "box": "Inbox · Dec 31", "tag": "Sample",
 "rows": [{"who": "Ana · Bloom Café", "what": "Final logo files?"}, {"who": "Mark · DevShop", "what": "Invoice question"}],
 "mark": "Sagot na ✓", "stamp": "WALANG NAIWAN ✓", "captions": ["The question.", "The fix."]}
```

#### `inblink`: the one-time connect and the safety switch; a browser card whose three step tiles light in turn, then a phone + sheet whose connector switch slides on and whose Permission row flips to Manually approve

| Field | Meaning |
| --- | --- |
| `url` | The browser bar, up to 26 (default "claude.ai › Connectors"). |
| `steps` | Exactly 3 step tiles up to 20 (itemAt 0.4, 0.4). |
| `sheetAt`, `app`, `toggleAt` | The + sheet rises at `sheetAt` (L × 0.5); the connector row, up to 14, gets its switch tapped on at `toggleAt` (sheet + 1.2). |
| `perm`, `permAt` | The Permission row's new value, up to 18 (default "Manually approve"), tapped at `permAt` (toggle + 1.4). |

```json
{"id": "link", "type": "inblink", "steps": ["Connectors › Gmail", "Connect", "Sign in sa Google"], "app": "Gmail",
 "captions": ["Connect once.", "Turn it on, Manually approve."]}
```

#### `inbask`: the prompt, then the list; a composer types and sends, a reply card's rows land with urgency pills and 🔗 chips, the finger taps a link and the original email peeks out

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 4 prompt lines up to 42 (itemAt 0.5, 0.45; keys); send pops 0.3 s after the last. |
| `listAt`, `tag` | The reply card replaces the composer at `listAt` (send + 0.8); an optional header tag, up to 10. |
| `rows` | 2 to 3 `{"who": up to 8, "what": up to 20, "level": up to 10, "at"}` (listAt + 0.4, 0.6 s apart); the first pill is coral, the second amber, the third teal. |
| `link`, `linkAt` | The peek card's label, up to 24 (default "✉️ <first who> · original email"); the finger taps the first 🔗 at `linkAt` (L × 0.8). |

```json
{"id": "ask", "type": "inbask", "lines": ["Check my Gmail for client emails", "I haven't replied to."],
 "rows": [{"who": "Ana", "what": "final logo files", "level": "Urgent"}, {"who": "Mark", "what": "invoice question", "level": "Jan 4"}],
 "captions": ["The prompt.", "The links."]}
```

#### `inbsend`: the replies and the approval; a bubble types, a draft email unfolds and types, a send bubble types, an approval sheet slides up, Allow once is tapped, the draft flies off and a sent chip pops

| Field | Meaning |
| --- | --- |
| `ask`, `ask2`, `askAt` | The bubble's line, up to 32, and an optional second, up to 32; the bubble pops at `askAt` (0.4), each line types in turn (keys). |
| `to`, `draft`, `draftAt` | The draft's recipient, up to 18; 1 to 3 draft lines up to 28 that type in turn from `draftAt` + 0.4 (ask end + 0.6). |
| `send`, `sendAt` | The send bubble's line, up to 32 (L × 0.5, after the draft). |
| `tool`, `toolAt`, `allowAt` | The approval sheet's action, up to 18 (default "Reply to email"), at `toolAt` (send end + 0.6); Allow once is tapped at `allowAt` (tool + 1.4). |
| `sent` | Optional chip, up to 18, 0.8 s after the tap. |

```json
{"id": "send", "type": "inbsend", "ask": "Write a short reply to each.", "to": "Ana", "draft": ["Hi Ana! Thanks for waiting."],
 "send": "Send the reply to Ana.", "sent": "✉️ Sent", "captions": ["Draft.", "Approve."]}
```

#### `inbtips`: three postcards that slide in from the right, each with a postage stamp that thumps on, an amber warning strip

| Field | Meaning |
| --- | --- |
| `head` | Up to 24 characters (`*teal*`). |
| `tips` | Exactly 3 `{"icon": up to 4, "big": up to 12, "sub": up to 30, "at"}` (itemAt 0.5, 0.6). |
| `warn`, `warnAt` | Optional amber strip, up to 44 (L × 0.8). |

```json
{"id": "tips", "type": "inbtips", "head": "Para *safe*", "tips": [{"icon": "✋", "big": "Hindi Auto", "sub": "sa Auto, walang tanong"},
 {"icon": "👀", "big": "Basahin", "sub": "bago Allow"}, {"icon": "🗑️", "big": "Delete chat", "sub": "burado ang data"}], "warn": "Sample lang", "captions": ["Tips.", "Delete."]}
```

#### `lskq`: the question hook with the result on screen; a doc card whose tabs pop and whose quoted lines type, a "who" badge, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 34 characters (`*teal*`, `_coral_`). |
| `title`, `tag`, `who` | The doc title, up to 34; an optional tag, up to 14 (e.g. "Sample doc"); an optional badge, up to 10 (e.g. "👵 Lola"), that pops after the lines. |
| `tabs` | 2 to 3 tab labels up to 12 (itemAt 0.5, 0.3; the first is the open tab). |
| `lines` | 1 to 3 quoted lines up to 38; they type one after another from the last tab + 0.4 (keys). |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 (L × 0.8). |

```json
{"id": "hook", "type": "lskq", "head": "Kwento ni Lola, *saan mapupunta?*", "title": "Mga kwento ni Lola para kay Kyra", "tag": "Sample doc",
 "tabs": ["Batangas", "Si Lolo"], "lines": ["“Sa Batangas ako lumaki.”"], "stamp": "NAITALA NA ✓", "captions": ["The question.", "The fix."]}
```

#### `lskset`: the voice-mode setup; a settings card whose Voice mode Language row flips to Tagalog with a Beta badge, then a mic tile crossed out and a sound-wave tile ticked

| Field | Meaning |
| --- | --- |
| `path` | The card title, up to 32 (e.g. "Settings › Voice and dictation"). |
| `from`, `lang`, `badge`, `pickAt` | The row's old value, up to 10 (default "English"), the new one, up to 10 (default "Tagalog"), and its badge, up to 8 (default "Beta"); the finger taps and the value flips at `pickAt` (L × 0.3). |
| `mic`, `wave` | `{"big": up to 18, "sub": up to 28, "at"}` tiles (mic L × 0.55, wave L × 0.7); 0.5 s after the wave tile the mic gets a coral ✕ and the wave a teal ✓, and the wave bars pulse (a hum). |

```json
{"id": "set", "type": "lskset", "path": "Settings › Voice and dictation", "mic": {"big": "Mic", "sub": "dictation: text lang"},
 "wave": {"big": "Sound wave", "sub": "voice mode: nag-uusap"}, "captions": ["Language.", "Sound wave."]}
```

#### `lsktalk`: the typed prompt, then the voice interview; a composer types and sends, the voice card takes its place with a pulsing orb, transcript bubbles alternate, Stop is tapped, a saved chip

| Field | Meaning |
| --- | --- |
| `lines`, `sendAt` | 1 to 4 prompt lines up to 38 (itemAt 0.5, 0.45; keys); send pops at `sendAt` (last line end + 0.3). |
| `voiceAt`, `tag` | The voice card rises at `voiceAt` (send + 0.8); an optional header tag, up to 12. The orb pulses from voiceAt + 0.4 to Stop (a hum). |
| `turns` | 2 to 4 `{"who": "claude" or "lola", "text": up to 34, "at"}` bubbles (voiceAt + 0.8, 1.2 s apart). |
| `stopAt`, `saved` | The finger taps Stop at `stopAt` (L × 0.85); the optional saved chip, up to 26, pops 0.5 s later. |

```json
{"id": "talk", "type": "lsktalk", "lines": ["Interview my mom about her stories.", "One short question at a time."],
 "turns": [{"who": "claude", "text": "Saan po kayo lumaki?"}, {"who": "lola", "text": "Sa Batangas."}], "saved": "📝 Naka-save sa chat ✓", "captions": ["Type.", "Talk."]}
```

#### `lskdoc`: text in the same chat, then the doc; a bubble types, Claude's question pops, a doc card rises with its tabs and lines, a chip

| Field | Meaning |
| --- | --- |
| `ask`, `ask2`, `askAt` | The bubble's line, up to 38, and an optional second line, up to 38; the bubble pops at `askAt` (0.4), each line types in turn (keys). |
| `question`, `qAt` | Optional Claude question bubble, up to 32 (ask end + 0.5). |
| `title`, `docAt` | The doc title, up to 34; the card rises at `docAt` (question + 1.2). |
| `tabs`, `lines` | 2 to 4 tabs up to 12 (docAt + 0.4, 0.4 s apart); 0 to 2 lines up to 38 that type after the last tab. |
| `chip`, `chipAt` | Optional chip in the card's corner, up to 26 (L × 0.85). |

```json
{"id": "doc", "type": "lskdoc", "ask": "Make a doc from her stories.", "question": "Anong title ang gusto mo?", "title": "Mga kwento ni Lola",
 "tabs": ["Batangas", "Si Lolo"], "chip": "📂 Nasa Artifacts tab", "captions": ["Ask.", "The doc."]}
```

#### `lsktips`: three polaroids pinned on a string that swing down, an amber warning strip

| Field | Meaning |
| --- | --- |
| `head` | Up to 24 characters (`*teal*`). |
| `tips` | Exactly 3 `{"icon": up to 4, "big": up to 12, "sub": up to 28, "at"}` (itemAt 0.5, 0.6). |
| `warn`, `warnAt` | Optional amber strip, up to 44 (L × 0.7). |

```json
{"id": "tips", "type": "lsktips", "head": "Tatlong *tip*", "tips": [{"icon": "📱", "big": "Ilapit", "sub": "ang phone kay Lola"},
 {"icon": "📖", "big": "Basahin", "sub": "sa kanya"}, {"icon": "🔗", "big": "Link", "sub": "web o desktop"}], "warn": "Sample lang", "captions": ["Tips.", "Share."]}
```

#### `gcdq`: the question hook with the result on screen; a Google-Calendar-style day whose duty blocks drop in, in the two parents' colors, beside grey meetings, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 30 characters (`*teal*`, `_coral_`). |
| `day`, `tag` | Optional day title, up to 16 (default "Mon · Jan 4"), and a tag, up to 16 (e.g. "Sample plan"). |
| `people` | Optional 2 names up to 8 (default `["Papa", "Mama"]`): parent 0 is teal, parent 1 coral; the legend adds "· Kyra duty". |
| `meets` | Optional 0 to 3 `{"text": up to 14, "from", "to"}` grey dashed meetings in the right lane, labeled with their start time (fade in at 0.3 s). Hours run 8 to 17 in half hours (13.5 = 1:30 PM). |
| `blocks` | 2 to 6 `{"who": 0 or 1, "from", "to", "at"}` duty blocks in the left lane, no overlaps (itemAt 0.5, 0.25; they drop in with a bounce). |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 (L × 0.8). |

```json
{"id": "hook", "type": "gcdq", "head": "Sino ang *bantay?*", "tag": "Sample plan", "meets": [{"text": "Client call", "from": 13, "to": 14}],
 "blocks": [{"who": 1, "from": 8, "to": 10}, {"who": 0, "from": 10, "to": 12}], "stamp": "MAY HATIAN NA ✓", "captions": ["The question.", "The fix."]}
```

#### `gcdlink`: the one-time connect; a browser card whose three numbered steps tick, then a Claude app panel where a finger flips the connector's switch on, chips

| Field | Meaning |
| --- | --- |
| `url` | Optional address pill, up to 26 (default "claude.ai › Connectors"). |
| `steps` | Exactly 3 steps up to 30 (itemAt 0.5, 0.5); each number turns into a teal check 0.5 s after its step lands. |
| `app`, `panelAt`, `toggleAt` | The connector row in the app panel, up to 20; the panel rises at `panelAt` (last step + 0.8) and the switch flips on at `toggleAt` (panel + 0.8). |
| `chips` | Optional 0 to 3 chips up to 26 (toggle + 0.6, 0.6 s apart, or their own `at`). |

```json
{"id": "link", "type": "gcdlink", "steps": ["Google Calendar → Connect", "Sign in sa Google", "Connected ✓"], "app": "Google Calendar",
 "chips": ["🆓 Free plan ✓", "1x lang ang setup"], "captions": ["Connect once.", "Turn it on."]}
```

#### `gcdask`: the prompt and the plan; a Claude composer whose prompt lines type, a send tap, then a plan card whose rows land tagged with each parent

| Field | Meaning |
| --- | --- |
| `lines`, `sendAt` | 1 to 5 prompt lines up to 44 (itemAt 0.5, 0.45; min(1.6, 0.045 × length) s, keys); send pops at `sendAt` (last line end + 0.3). |
| `planHead`, `planAt` | Optional plan card title, up to 24 (default "Plan muna, bago i-add"); the card rises at `planAt` (send + 0.6). |
| `people` | Optional 2 names up to 8 (default Papa / Mama). |
| `plan` | 2 to 5 `{"time": up to 12, "who": 0 or 1, "note": up to 22, "at"}` rows (planAt + 0.4, 0.5 s apart, or their own `at`). |

```json
{"id": "ask", "type": "gcdask", "lines": ["Check my calendar for Monday, January 4.", "Show me the plan first."],
 "plan": [{"time": "8–10 AM", "who": 1}, {"time": "10 AM–12 PM", "who": 0, "note": "call ni misis"}], "captions": ["The prompt.", "The plan."]}
```

#### `gcdadd`: the OK and the events; a chat bubble types, an approval card's Allow once is tapped, then events drop into the day with a guest badge

| Field | Meaning |
| --- | --- |
| `ask`, `ask2`, `askAt` | The bubble's line, up to 44, and an optional second line, up to 44; the bubble pops at `askAt` (0.4), each line types in turn (keys). |
| `tool`, `toolAt`, `allowAt` | The approval card's tool name, up to 22 (default "Create event"); it pops at `toolAt` (ask end + 0.4) and the finger taps Allow once at `allowAt` (tool + 1.2). |
| `day`, `addAt` | Optional day title, up to 16; the card folds away and the day rises at `addAt` (allow + 0.5). |
| `events` | 2 to 6 `{"who": 0 or 1, "from", "to"}` (hours 8 to 17, no overlaps); they drop in 0.35 s apart (a plop each). |
| `guest`, `people` | Optional guest badge text, up to 12 (default "Misis"), and 2 names up to 8. |
| `note`, `noteAt` | Optional dashed note chip where the approval card was, up to 40 (L × 0.85). |

```json
{"id": "add", "type": "gcdadd", "ask": "OK. Add each block to my calendar.", "ask2": "Add my wife as a guest.", "events": [{"who": 1, "from": 8, "to": 10},
 {"who": 0, "from": 10, "to": 12}], "note": "✉️ Puwedeng ma-email ang guest", "captions": ["The OK.", "The events."]}
```

#### `gcdtips`: approve it yourself, shared calendars, check it; three tear-off calendar pages that flip down, an amber warning strip

| Field | Meaning |
| --- | --- |
| `head` | Up to 24 characters (`*teal*`). |
| `tips` | Exactly 3 `{"icon": up to 4, "big": up to 14, "sub": up to 34, "at"}` (itemAt 0.5, 0.6). |
| `warn`, `warnAt` | Optional amber strip, up to 44 (L × 0.7). |

```json
{"id": "tips", "type": "gcdtips", "head": "Para *sigurado*", "tips": [{"icon": "✋", "big": "Needs approval", "sub": "ikaw ang mag-a-approve"},
 {"icon": "👀", "big": "Shared cal", "sub": "makikita rin ni Claude"}, {"icon": "🔍", "big": "I-check", "sub": "ang oras sa Google Calendar"}], "warn": "Sample plan lang", "captions": ["Approve.", "Check."]}
```

#### `wbdq`: the question hook with the result on screen; a whiteboard whose three sections land with their sticky notes, arrows drawing between them, a stamp

| Field | Meaning |
| --- | --- |
| `head` | The question on top, up to 30 characters (`*teal*`, `_coral_`). |
| `title`, `tag` | Optional board title, up to 24 (default "Whiteboard"), and a tag, up to 16 (e.g. "Sample board"). |
| `groups` | Exactly 3 `{"name": up to 12, "items": 1 to 2 notes up to 16, "at"}` (itemAt 0.4, 0.25); notes pop 0.12 s apart. |
| `linksAt` | Optional: the two arrows between the sections' first notes draw (last section + 0.4; 0.3 s each, scribbles). |
| `stamp`, `stampAt` | Optional teal stamp, up to 18 (L × 0.8). |

```json
{"id": "hook", "type": "wbdq", "head": "Magulo pa ang *bahay?*", "tag": "Sample board", "groups": [{"name": "Linis", "items": ["Clean the fridge"]},
 {"name": "Errands", "items": ["Market run"]}, {"name": "Media Noche", "items": ["Cook on the 31st"]}], "stamp": "MAY PLANO NA ✓", "captions": ["The question.", "The fix."]}
```

#### `wbdask`: the dictated brain dump; a Claude composer with a pulsing mic while the dump lines appear, a send arrow, a whiteboard artifact card, chips

| Field | Meaning |
| --- | --- |
| `lines` | 1 to 5 dictated lines up to 46 (itemAt 0.5, 0.45); each appears in min(1.6, 0.045 × length) s (keys); the mic rings pulse every 1 s until `doneAt` (hums). |
| `doneAt`, `sendAt` | Optional: dictation ends (last line end + 0.3); the send arrow pops (done + 0.5). |
| `card`, `cardAt` | The whiteboard card's title, up to 26; it slides in at `cardAt` (send + 0.5) with "Whiteboard · nasa Artifacts tab". |
| `chips`, `chipsAt` | Optional 1 to 4 chips up to 30 (`cardAt` + 0.8, 0.6 s apart, or their own `at`). |

```json
{"id": "ask", "type": "wbdask", "lines": ["Make a whiteboard for our house reset.", "Group it and show what comes first."], "card": "New Year house reset",
 "chips": ["🆓 Free plan ✓", "⏳ Rolling out pa"], "captions": ["The dump.", "The board."]}
```

#### `wbdsort`: Claude organizes the dump; sticky notes pop scattered, fly into three dashed sections, and dependency arrows draw between them

| Field | Meaning |
| --- | --- |
| `title` | Optional board title, up to 24. |
| `groups` | Exactly 3 section names up to 12. |
| `notes` | 4 to 7 `{"text": up to 16, "group": 0 to 2, "at"}` (itemAt 0.3, 0.2), at most 3 per section; they fly in at `sortAt` (L × 0.35), 0.12 s apart (a plop each). |
| `links`, `linkAt` | Optional 0 to 3 `[from, to]` note indexes; arrows draw at `linkAt` (L × 0.62), 0.45 s apart (scribbles). |
| `rule`, `ruleAt` | Optional rule tag, up to 30 (last arrow + 0.5). |

```json
{"id": "sort", "type": "wbdsort", "groups": ["Linis", "Errands", "Media Noche"], "notes": [{"text": "Decor down", "group": 0}, {"text": "Clean the fridge", "group": 0},
 {"text": "Market run", "group": 1}, {"text": "Cook on the 31st", "group": 2}], "links": [[1, 2], [2, 3]], "rule": "Arrows = ano ang mauuna", "captions": ["Groups.", "Arrows."]}
```

#### `wbdtime`: the timeline and the gap; an ask bubble types, three day columns rise on a timeline, a second ask types and a dashed new sticky lands with a sparkle

| Field | Meaning |
| --- | --- |
| `ask`, `askAt` | The ask, up to 38; the bubble pops at `askAt` (0.4) and types 0.3 s later (keys). |
| `days`, `daysAt` | Exactly 3 `{"day": up to 8, "items": 1 to 2 notes up to 16}`; the board rises at `daysAt` (ask end + 0.3), the timeline line draws, columns rise 0.35 s apart. |
| `gapAsk`, `gapAt` | Optional second ask, up to 44 (L × 0.55; keys). |
| `gap`, `gapNoteAt` | Optional `{"text": up to 18, "day": 0 to 2}`: the dashed sticky lands in that day (gap ask end + 0.4) with a sparkle. |
| `note`, `noteAt` | Optional dashed note chip, up to 34 (L × 0.85). |

```json
{"id": "time", "type": "wbdtime", "ask": "Turn it into a timeline, Dec 29–31.", "days": [{"day": "Dec 29", "items": ["Decor down"]}, {"day": "Dec 30", "items": ["Market run"]},
 {"day": "Dec 31", "items": ["Cook Media Noche"]}], "gapAsk": "What's missing between market and cooking?", "gap": {"text": "Check the gas tank", "day": 1}, "captions": ["Timeline.", "Gap."]}
```

#### `wbdtips`: where the board lives and what Free can do; three pinned sticky-note cards that swing down, an amber warning strip

| Field | Meaning |
| --- | --- |
| `head` | Up to 24 characters (`*teal*`). |
| `tips` | Exactly 3 `{"icon": up to 4, "big": up to 12, "sub": up to 34, "at"}` (itemAt 0.5, 0.6). |
| `warn`, `warnAt` | Optional amber strip, up to 44 (L × 0.7). |

```json
{"id": "tips", "type": "wbdtips", "head": "Para *sulit*", "tips": [{"icon": "📂", "big": "Artifacts", "sub": "nandoon ang board"}, {"icon": "🔒", "big": "Private", "sub": "sa Free; screenshot"},
 {"icon": "💬", "big": "Sa chat", "sub": "walang Ask Claude sa board sa app"}], "warn": "Sample board lang", "captions": ["Where.", "Free."]}
```

#### `askcard`: the hook question, two term tiles and a not-equal sign (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | The question, up to 22 characters; its `?` wobbles. |
| `left`, `right` | The two terms, up to 10 characters each: a teal tile with a drop, a coral tile with a splash. |
| `leftAt`, `rightAt`, `signAt` | Optional beats for the tiles and the sign. |
| `sign` | Optional, up to 2 characters (default `≠`). `note` optional small line below, up to 24. |

```json
{"id": "hook", "type": "askcard", "ask": "Lungad ba o suka?", "left": "LUNGAD", "right": "SUKA",
 "leftAt": "c0+0.4", "rightAt": "c0+0.9", "signAt": "c1", "captions": ["Lungad ba, o suka?", "Hindi sila pareho."]}
```

#### `shirtspot`: a dad's shirt, chips tick in, a wet spot spreads and drips, a thought bubble

| Field | Meaning |
| --- | --- |
| `spot`, `spotAt` | The sticker that slams in with the spot, up to 18 characters. |
| `chips` | Optional 0 to 3 `{"text": up to 16, "at"}` (each gets a ✓). |
| `tag` | Optional small label on top, up to 20 characters. |
| `thought`, `thoughtAt` | Optional bubble below, up to 24 characters. |

```json
{"id": "shirt", "type": "shirtspot", "tag": "KAKADEDE LANG", "chips": [{"text": "Dede", "at": "c0"}],
 "spot": "Basa na naman", "spotAt": "c1", "thought": "Okay lang ba siya?", "captions": ["Kakadede lang.", "Basa na naman."]}
```

#### `splitflow`: two panels side by side, each with a stomach doodle and its lines

| Field | Meaning |
| --- | --- |
| `left`, `right` | `{"tag": up to 14, "title": up to 10, "art": "calm" or "force", "at", "lines": 1 to 3 of {"text": up to 24, "at"}}`. `calm` draws a gentle wavy arrow up; `force` a big arrow with squeeze marks while the stomach squeezes. |

```json
{"id": "lesson", "type": "splitflow",
 "left": {"tag": "SPIT-UP", "title": "LUNGAD", "art": "calm", "at": "c0", "lines": [{"text": "Walang pwersa", "at": "c0"}]},
 "right": {"tag": "VOMITING", "title": "SUKA", "art": "force", "at": "c1", "lines": [{"text": "Malakas, may pwersa", "at": "c1"}]},
 "captions": ["Lungad: walang pwersa.", "Suka: may pwersa."]}
```

#### `facegrid`: a line, doodle baby faces pop in, then a track fills

| Field | Meaning |
| --- | --- |
| `line` | The line on top, up to 26 characters (`*teal*` markup). |
| `faces`, `facesAt` | 4 to 12 faces (every third has a bow). |
| `track`, `trackAt`, `from`, `to` | Optional card: label up to 26, a bar that fills, end labels up to 10. |

```json
{"id": "common", "type": "facegrid", "line": "Very common ang *lungad*.", "faces": 12, "track": "Gumaganda habang lumalaki",
 "from": "NEWBORN", "to": "LUMALAKI", "trackAt": "c1", "captions": ["Very common 'to.", "Gumaganda habang lumalaki."]}
```

#### `flagstack`: red-flag cards with a waving flag and a source chip, then a banner

| Field | Meaning |
| --- | --- |
| `flags` | 1 to 4 of `{"text": up to 26, "src": up to 16, "at"}`; `src` names the source that backs the flag. |
| `title` | Optional small label on top, up to 22 characters. |
| `banner`, `bannerAt` | Optional banner that slams in last, up to 16 characters (`PEDIA AGAD`). |

```json
{"id": "flags", "type": "flagstack", "title": "RED FLAGS", "flags": [{"text": "May dugo ang suka o lungad", "src": "AAP · NHS", "at": "c1"}],
 "banner": "PEDIA AGAD", "bannerAt": "c1+1", "captions": ["Ito ang ilang red flags.", "May dugo? Pedia agad."]}
```

#### `refcard`: "Hindi hula. Research 'to." and the numbered references card

| Field | Meaning |
| --- | --- |
| `headline` | Optional, up to 30 characters with markup. |
| `refs` | 1 to 5 of `{"name": up to 22, "detail": up to 30, "at"}`; each row ticks ✓. |
| `checked` | Month the sources were checked, `"MM/YYYY"`. |
| `chip`, `chipAt` | Optional amber chip below, up to 28 characters (`📌 Links nasa description`). |

```json
{"id": "sources", "type": "refcard", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026",
 "refs": [{"name": "AAP", "detail": "HealthyChildren.org"}], "chip": "📌 Links nasa description", "captions": ["Hindi hula. Research 'to."]}
```

#### `pediacard`: the closing teal card with a beating heart, and a stethoscope that draws itself

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters (`PARA SIGURADO 💛`). |
| `lines` | 1 to 3 of `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "pediacard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}],
 "captions": ["Para sigurado, si pedia pa rin ang best na kausap."]}
```

#### `checkcry`: check chips tick in, then a crying baby doodle and the question (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `checks` | 1 to 3 `{"text": up to 16, "at"}`, each with a ✓. |
| `ask`, `cryAt` | The question, up to 22 characters (its `?` wobbles); tears, sound waves and the question start at `cryAt`. |

```json
{"id": "hook", "type": "checkcry", "ask": "Iyak pa rin?", "checks": [{"text": "Busog", "at": "c0"}], "cryAt": "c1",
 "captions": ["Busog na.", "Pero iyak pa rin?"]}
```

#### `duskroom`: a sunset window, a wall clock, a shaking crib, a thought bubble and a chip

| Field | Meaning |
| --- | --- |
| `time` | Clock label, up to 8 characters (`6:00 PM`). The sky darkens and the moon rises across the scene. |
| `tag` | Optional small label on top, up to 20. |
| `bubble`, `bubbleAt` | Optional thought bubble, up to 20. `chip`, `chipAt` optional small chip, up to 24. |

```json
{"id": "dusk", "type": "duskroom", "time": "6:00 PM", "bubble": "Ano'ng mali?", "bubbleAt": "c0+1", "chip": "🔍 So I looked it up", "chipAt": "c1",
 "captions": ["Six p.m. na naman.", "So I looked it up."]}
```

#### `ruleof3`: a big title, a note, counter tiles that drop in and count up, a source chip

| Field | Meaning |
| --- | --- |
| `title` | Up to 14 characters. `note`, `noteAt` optional line, up to 40. |
| `tiles` | 1 to 3 `{"big": up to 3 ("3+" counts up to 3), "label": up to 14, "at"}`. |
| `src`, `srcAt` | Optional source chip, up to 16. |

```json
{"id": "rule", "type": "ruleof3", "title": "COLIC?", "tiles": [{"big": "3+", "label": "ORAS / ARAW", "at": "c1"}], "src": "NHS",
 "captions": ["Baka colic.", "More than three hours a day."]}
```

#### `cuebaby`: a crying baby doodle in the middle, cue tags pop in around her

| Field | Meaning |
| --- | --- |
| `line` | Line on top, up to 26 characters (`*teal*` markup). |
| `cues` | 2 to 5 `{"text": up to 16, "at"}`: left and right of the baby, the fifth below. |
| `src`, `srcAt` | Optional source chip, up to 16. |

```json
{"id": "signs", "type": "cuebaby", "line": "Madalas sa *gabi.*", "cues": [{"text": "Pulang mukha", "at": "c0"}, {"text": "Kuyom ang kamao", "at": "c1"}],
 "captions": ["Pulang mukha,", "kuyom ang kamao."]}
```

#### `monthpath`: a road draws itself from a start pin to a sun, the end pin slams in, a note chip

| Field | Meaning |
| --- | --- |
| `from`, `fromAt`, `to`, `toAt` | Start and end pins, up to 14 characters each; the road draws between the two beats. |
| `line` | Optional line on top, up to 26. `note`, `noteAt` optional dashed chip, up to 28. `src` optional, up to 16. |

```json
{"id": "months", "type": "monthpath", "from": "ILANG LINGGO", "to": "3–4 MONTHS", "toAt": "c0+1.5",
 "captions": ["Usually nawawala by three to four months."]}
```

#### `soothekit`: tool cards drop in with moving doodles (rocking arms, a spinning fan, a pacifier)

| Field | Meaning |
| --- | --- |
| `tools` | 1 to 3 `{"icon": "hold", "noise" or "pacifier", "text": up to 20, "at"}`. |
| `title` | Optional, up to 22 (markup). `src`, `srcAt` optional chip, up to 16. |

```json
{"id": "soothe", "type": "soothekit", "tools": [{"icon": "hold", "text": "Karga + hele", "at": "c0"}, {"icon": "pacifier", "text": "Pacifier", "at": "c1"}],
 "captions": ["Karga at hele,", "o pacifier."]}
```

#### `breakcard`: for the parent, a crib and a door that swings open, numbered steps, then a warning card

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters (`PARA SA'YO, PAPA`). |
| `steps` | 1 to 3 `{"text": up to 28, "at"}`; the door opens on the last one. |
| `warn`, `warnAt` | The dark warning card with a no-shake sign, up to 22. `src` optional chip, up to 16. |

```json
{"id": "papa", "type": "breakcard", "tag": "PARA SA'YO, PAPA", "steps": [{"text": "Lumabas ng ilang minuto", "at": "c0"}],
 "warn": "HUWAG I-SHAKE SI BABY", "warnAt": "c1", "src": "AAP", "captions": ["Lumabas ng ilang minuto.", "Huwag siyang i-shake."]}
```

#### `alertladder`: red flags in tiers, an emergency tier with a siren and a pedia tier with a stethoscope

| Field | Meaning |
| --- | --- |
| `tiers` | 1 to 2 `{"label": up to 16, "tone": "er" or "pedia", "src": up to 16, "labelAt", "flags": 1 to 3 of {"text": up to 26, "at"}}`. The label slams onto the header at `labelAt`. |
| `title` | Optional small label on top, up to 22. |

```json
{"id": "flags", "type": "alertladder", "tiers": [{"label": "PEDIA AGAD", "tone": "pedia", "src": "NHS", "labelAt": "c1",
 "flags": [{"text": "Hindi bumibigat nang tama", "at": "c0"}]}], "captions": ["Hindi bumibigat nang tama?", "Pedia agad."]}
```

#### `shelfrefs`: "Hindi hula." and MGA PINAGBATAYAN, each source drops onto a stack of books

| Field | Meaning |
| --- | --- |
| `books` | 1 to 5 `{"name": up to 20, "detail": up to 26, "at"}`, numbered from the bottom of the stack. |
| `checked` | `"MM/YYYY"`. `headline` optional, up to 30. `chip`, `chipAt` optional, up to 28. |

```json
{"id": "sources", "type": "shelfrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026",
 "books": [{"name": "AAP", "detail": "HealthyChildren.org"}], "chip": "📌 Links nasa description", "captions": ["Hindi hula. Research 'to."]}
```

#### `heartnote`: the closing teal note taped to the page, a heart draws itself and beats, a stamp

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters (`PARA SIGURADO 💛`). |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. `stamp`, `stampAt` optional, up to 14. |

```json
{"id": "pedia", "type": "heartnote", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}],
 "captions": ["Para sigurado, si pedia pa rin ang best na kausap."]}
```

#### `swirlhook`: a phone spins rainbow rings, a crying baby face goes calm, the ask lands

| Field | Meaning |
| --- | --- |
| `ask`, `askAt` | The big question, up to 14 characters (`*teal*` markup); `?` wobbles. |
| `tag` | Optional mono tag on top, up to 22. `calmAt`: when the face stops crying and the light rings glow in its eyes. |

```json
{"id": "hook", "type": "swirlhook", "tag": "HYPNOTIC LIGHT SHOW", "ask": "Magic?", "calmAt": "c1",
 "captions": ["Iyak nang iyak si baby,", "tahimik agad. Magic?"]}
```

#### `feedscroll`: a phone feed scrolls swirl-video thumbnails, a dad doodle thinks, a bubble and a chip

| Field | Meaning |
| --- | --- |
| `thumbs` | 1 to 3 `{"title": up to 22, "views": up to 10}`; the feed loops through them. |
| `bubble`, `bubbleAt` | Optional thought bubble, up to 18. `chip`, `chipAt` optional chip that slams in, up to 24. |

```json
{"id": "feed", "type": "feedscroll", "thumbs": [{"title": "Hypnotic baby lights", "views": "12M views"}], "bubble": "Okay ba 'to?", "bubbleAt": "c1",
 "captions": ["Lagi 'tong nasa feed ko.", "Okay ba 'to?"]}
```

#### `agegate`: age gates slide in, a phone gets crossed out, the rule and its source badge, a note chip

| Field | Meaning |
| --- | --- |
| `gates` | 1 to 2 `{"age": up to 20, "text": up to 20, "sub": optional up to 24, "src": up to 8, "at"}`. |
| `title` | Optional, up to 24 (markup). `note`, `noteAt` optional dashed chip up to 42, `noteSrc` up to 8. |

```json
{"id": "rules", "type": "agegate", "gates": [{"age": "WALA PANG 1 TAON", "text": "Wala munang screen", "src": "WHO", "at": "c0"}],
 "captions": ["WHO: wala pang one year old? Wala munang screen."]}
```

#### `swapcards`: each card starts as a crossed-out phone and flips to an activity doodle

| Field | Meaning |
| --- | --- |
| `cards` | 1 to 3 `{"icon": "book", "tummy" or "floor", "text": up to 16, "sub": optional up to 22, "at"}`; the flip lands at `at`. |
| `title` | Optional, up to 24 (markup). `src`, `srcAt` optional chip, up to 16. |

```json
{"id": "instead", "type": "swapcards", "cards": [{"icon": "book", "text": "Kwento + basa", "at": "c0"}], "src": "WHO",
 "captions": ["Kwentuhan at basahan si baby."]}
```

#### `lolacall`: a phone rings, a video call opens on a waving grandma, hearts float, an OK badge stamps in

| Field | Meaning |
| --- | --- |
| `name` | Who is calling, up to 10 (`Lola`). `okAt`: when the "✓ PWEDE" badge stamps in. |
| `tag` | Optional mono tag, up to 20. `src` optional, up to 8, shown in the badge. |

```json
{"id": "lola", "type": "lolacall", "name": "Lola", "okAt": "c1", "src": "AAP",
 "captions": ["Video call kay Lola?", "Pwede 'yan."]}
```

#### `pinboard`: the sources scene as a cork board, numbered index cards get pinned up with a tick

| Field | Meaning |
| --- | --- |
| `pins` | 1 to 4 `{"name": up to 12, "detail": optional up to 26, "at"}`. `checked`: month checked, like `12/2026`. |
| `headline` | Optional, up to 30 (markup). `chip`, `chipAt` optional, up to 28. |

```json
{"id": "sources", "type": "pinboard", "checked": "12/2026", "pins": [{"name": "WHO", "detail": "Under-5 guidelines, 2019"}],
 "captions": ["Hindi hula. Research 'to."]}
```

#### `stethnote`: a stethoscope draws itself, its chestpiece a beating heart, over the closing teal card

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters (`PARA SIGURADO 💛`). |
| `lines` | 1 to 3 `{"text": up to 48, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "stethnote", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}],
 "captions": ["Para sigurado, si pedia pa rin ang best na kausap."]}
```

#### `hichook`: a baby face jolts with each hiccup while "HIK!" bubbles pop around it; the ask lands

| Field | Meaning |
| --- | --- |
| `tag` | Optional, up to 22 characters, above the face. |
| `ask` | Up to 22 characters; lands at `askAt`. |

```json
{"id": "hook", "type": "hichook", "tag": "SINOK NI BABY", "ask": "Sinisinok na naman?", "askAt": "c1",
 "captions": ["Hik. Hik. Hik.", "Kakatapos lang dumede ni baby."]}
```

#### `threadhead`: a big baby head; a red thread draws itself across the forehead; a question bubble and a chip

| Field | Meaning |
| --- | --- |
| `label` | Optional, up to 22 characters, above the head. |
| `bubble` | Optional, up to 16 characters, at `bubbleAt`. |
| `chip` | Optional, up to 28 characters, at `chipAt`. |

```json
{"id": "thread", "type": "threadhead", "label": "SINULID SA NOO?", "bubble": "Okay lang ba?", "bubbleAt": "c1",
 "captions": ["Sinulid sa noo agad?", "O dapat bang mag-alala?"]}
```

#### `normalnote`: a notebook page; each line gets its box ticked with a source chip; a stopwatch chip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 22 characters, `*teal*` markup. |
| `items` | 1 to 3 `{"text": up to 26, "src": up to 14, "at"}`. |
| `timer` | Optional, up to 34 characters, at `timerAt`. |

```json
{"id": "normal", "type": "normalnote", "title": "Normal *'to*", "items": [{"text": "Normal sa newborns", "src": "MedlinePlus", "at": "c0"}],
 "timer": "Kadalasan, ilang minuto lang", "captions": ["Normal pala ang sinok sa newborns."]}
```

#### `feedpause`: the bottle tips away with a pause badge; action cards pop into a 2x2 grid; a tip strip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 22 characters. |
| `actions` | 1 to 4 `{"icon": "pos" \| "burp" \| "calm" \| "paci", "text": up to 16, "src": up to 16, "at"}`. |
| `tip` | Optional, up to 30 characters, at `tipAt`; `tipSrc` up to 12. |

```json
{"id": "fix", "type": "feedpause", "title": "Habang *dumedede?*", "actions": [{"icon": "burp", "text": "I-burp", "src": "AAP", "at": "c0"}],
 "captions": ["Kung habang dumedede: i-burp."]}
```

#### `sourcescan`: a magnifier searches source cards and finds nothing ("?"); a teal result card lands

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 26 characters. |
| `names` | 1 to 3 source names, up to 12 characters each. |
| `result` | Up to 28 characters, at `resultAt`; `resultSrc` up to 24. |

```json
{"id": "sinulid", "type": "sourcescan", "names": ["AAP", "MedlinePlus"], "result": "Kusa namang humihinto", "resultAt": "c1",
 "captions": ["Walang nabanggit ang sources.", "Kusa namang humihinto."]}
```

#### `flagsplit`: red flags in two lanes, a coral siren lane and a teal phone lane, each row with its source

| Field | Meaning |
| --- | --- |
| `groups` | 1 to 2 `{"label": up to 20, "tone": "er" \| "pedia", "items": 1 to 3 {"text": up to 34, "src": up to 22, "at"}}`. |

```json
{"id": "flags", "type": "flagsplit", "groups": [{"label": "EMERGENCY AGAD", "tone": "er", "items": [{"text": "Hirap huminga", "src": "Seattle Children's", "at": "c0"}]}],
 "captions": ["Hirap huminga? Emergency agad."]}
```

#### `refclip`: the sources scene as a clipboard; numbered lines write in with ticks; a checked stamp; a links chip

| Field | Meaning |
| --- | --- |
| `headline` | Optional, up to 30 characters. |
| `refs` | 1 to 6 `{"name": up to 22, "at"}`. |
| `checked` | The month the sources were checked, `"12/2026"`. |
| `chip` | Optional, up to 28 characters, at `chipAt`. |

```json
{"id": "sources", "type": "refclip", "checked": "12/2026", "refs": [{"name": "AAP · HealthyChildren", "at": "c0"}],
 "captions": ["Hindi hula. Research 'to."]}
```

#### `armscard`: arms rock a sleeping baby above the closing teal card; a heart beats; lines land

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters (`PARA SIGURADO 💛`). |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "armscard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}],
 "captions": ["Para sigurado, si pedia pa rin ang best na kausap."]}
```

#### `pathook`: the onesie baby, fussy, while dad's hand pats her back; an empty speech bubble wobbles; the ask lands

| Field | Meaning |
| --- | --- |
| `tag` | Optional, up to 22 characters, small coral label on top. |
| `ask` | Up to 24 characters, the big question (`*amber*` markup), at `askAt`. |

```json
{"id": "hook", "type": "pathook", "tag": "BURP NI BABY", "ask": "Ayaw pa rin *mag-burp?*", "askAt": 0.5,
 "captions": ["Tapik nang tapik, pero ayaw pa rin mag-burp?"]}
```

#### `airbelly`: a onesie tummy where air bubbles rise; a cause card with its source; a chip; sign chips in a row

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `cause` | Up to 26 characters, the cause card (`causeSrc` up to 12, at `causeAt`). |
| `chip` | Optional, up to 30 characters, slams in at `chipAt`. |
| `signs` | Optional, 1 to 4 texts up to 16 characters each, pop in a row at `signsAt` (`signsSrc` up to 12). |

```json
{"id": "why", "type": "airbelly", "title": "Bakit *i-burp?*", "cause": "Hangin = *iyak* o *lungad*", "causeSrc": "AAP", "causeAt": "c1",
 "signs": ["iyak", "arko ng likod"], "signsSrc": "NHS", "captions": ["So hinanap ko.", "'Yan ang pwedeng magpa-iyak o magpalungad sa kanya."]}
```

#### `burphold`: one burp hold with dad's hands (shoulder, lap or face down); a hand pats, then BURP!, a shake and a happy face

| Field | Meaning |
| --- | --- |
| `pose` | `shoulder` (over dad's shoulder), `lap` (sitting, leaning forward, chin held) or `facedown` (across the lap, head higher). |
| `title` | Up to 22 characters. |
| `chips` | 1 to 3 `{"text": up to 30, "src": up to 14, "warn": true for a red chip, "at"}`. |
| `burpAt` | Optional beat for the burp; the fists open and the face turns happy then. |

```json
{"id": "lap", "type": "burphold", "pose": "lap", "title": "2 · Upo sa *kandungan*", "burpAt": "c1+1",
 "chips": [{"text": "Baba, hindi leeg", "src": "NHS", "warn": true, "at": "c1"}],
 "captions": ["Two: paupuin sa kandungan, naka-lean forward.", "Hawakan ang baba, hindi ang leeg."]}
```

#### `burpclock`: a bottle with ounce marks that fills, dad's hand on it; cards land; a timer chip with a ticking hand

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 22 characters. |
| `cards` | 1 to 2 `{"text": up to 30, "at"}` with `*coral*` markup. |
| `timer` | Optional, up to 26 characters, at `timerAt` (`timerSrc` up to 14). |

```json
{"id": "when", "type": "burpclock", "title": "*Kailan?*", "cards": [{"text": "Bote: mga every *2-3 oz*", "at": "c0+0.8"}],
 "timer": "Mga 2 minuto, sapat na", "timerSrc": "NHS", "timerAt": "c1", "captions": ["Kailan? Every two to three ounces sa bote.", "Mga two minutes, sapat na."]}
```

#### `bikelegs`: the onesie baby on her back; dad's hand rubs her tummy, then holds her ankles and pedals slowly; relief

| Field | Meaning |
| --- | --- |
| `stamp` | Up to 18 characters (`OKAY LANG 'YAN`). |
| `chips` | 1 to 4 `{"text": up to 30, "src": up to 12, "warn", "at"}`. |
| `rubAt`, `pedalAt`, `reliefAt` | Optional beats: tummy rub starts, the pedalling starts (a dashed loop, bike wheels sketch in and fade), bubbles out and a happy "ahh~". |

```json
{"id": "noburp", "type": "bikelegs", "stamp": "OKAY LANG 'YAN", "rubAt": "c1", "pedalAt": "c1+1.4", "reliefAt": "c1+3",
 "chips": [{"text": "Tummy rub + bicycle legs", "src": "NHS", "at": "c1"}],
 "captions": ["Hindi nag-burp? Okay lang.", "I-massage ang tiyan, tapos dahan-dahang bicycle legs."]}
```

#### `pediaalarm`: a pulsing coral alarm card with a ringing bell, flag rows slide in, the source; a quieter teal note

| Field | Meaning |
| --- | --- |
| `label` | Up to 18 characters (`PEDIA AGAD`). |
| `items` | 1 to 4 `{"text": up to 36, "at"}`. |
| `src` | Optional, up to 14 characters, under the rows. |
| `note` | Optional, up to 72 characters, the non-urgent note at `noteAt` (`noteSrc` up to 14). |

```json
{"id": "flags", "type": "pediaalarm", "label": "PEDIA AGAD", "items": [{"text": "Sumisirit na suka", "at": "c0"}], "src": "NHS",
 "captions": ["Sumisirit na suka? Pedia agad."]}
```

#### `tickrefs`: "Hindi hula." and a numbered references card; each source writes in and a check ticks; a date stamp; a chip

| Field | Meaning |
| --- | --- |
| `headline` | Optional, up to 30 characters. |
| `refs` | 1 to 6 `{"name": up to 22, "at"}`. |
| `checked` | The month the sources were checked, `"12/2026"`. |
| `chip` | Optional, up to 28 characters, at `chipAt`. |

```json
{"id": "sources", "type": "tickrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026",
 "refs": [{"name": "AAP · HealthyChildren", "at": "c0+0.5"}], "captions": ["Hindi hula. Research 'to."]}
```

#### `wavebye`: the closing teal card; under it the onesie baby's happy face and dad's hand waving

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters (`PARA SIGURADO 💛`). |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "wavebye", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}],
 "captions": ["Para sigurado, si pedia pa rin ang best na kausap."]}
```

#### `startlepov`: dad's hands lower the baby into a crib at night; her arms fly out, a "!" burst, the crib shakes, she cries; the ask lands

| Field | Meaning |
| --- | --- |
| `tag` | Optional, up to 22 characters (a night pill such as "POV · 2 AM"). |
| `ask` | Up to 26 characters, `*teal*` markup, at `askAt`. |
| `dropAt` / `jumpAt` | Optional beats: the baby touches down, then startles (arms out, then back in with a cry). |

```json
{"id": "hook", "type": "startlepov", "tag": "POV · 2 AM", "ask": "Bakit siya *nagugulat?*", "dropAt": "c0+0.6", "jumpAt": "c1", "askAt": "c1+1.2",
 "captions": ["POV: dahan-dahan mo nang nilapag si baby.", "Tapos biglang, arms up! Gising na naman."]}
```

#### `nightsearch`: a night room, the baby (bow, name tag) startles in her crib now and then; dad's phone types a search, a result lights up

| Field | Meaning |
| --- | --- |
| `name` | Optional, up to 12 characters, on a tag on the crib. |
| `query` | Up to 30 characters, typed from `queryAt`. |
| `result` | Optional, up to 20 characters, highlighted at `resultAt`. |
| `chip` | Optional thought chip, up to 30 characters, at `chipAt`. |

```json
{"id": "kyra", "type": "nightsearch", "name": "Kyra", "query": "bakit nagugulat si baby", "queryAt": "c0+0.6", "result": "Moro reflex", "resultAt": "c1+0.4",
 "captions": ["Ganyan si Kyra halos gabi-gabi.", "Ano ba 'to? So hinanap ko."]}
```

#### `moroname`: the name on a label tape and an aka line; the baby acts out each step (arms open, arms back, cry); a "normal" chip

| Field | Meaning |
| --- | --- |
| `name` | Up to 16 characters. `aka` optional, up to 34. |
| `steps` | 1 to 3 `{"text": up to 24, "at"}`: step 1 opens her arms, step 2 brings them back in, step 3 makes her cry. |
| `chip` | Optional green chip, up to 26 characters (`chipSrc` up to 20), at `chipAt`. |

```json
{"id": "moro", "type": "moroname", "name": "MORO REFLEX", "aka": "madalas na tawag: nagugulat", "chip": "Normal sa newborn", "chipSrc": "AAP · MedlinePlus", "chipAt": "c0+1.2",
 "steps": [{"text": "Bubuka ang arms", "at": "c1"}, {"text": "Ibabalik sa katawan", "at": "c2"}],
 "captions": ["Moro reflex pala, o startle reflex. Normal sa newborn.", "Biglang bubuka ang arms niya,", "tapos babalik sa katawan."]}
```

#### `triggertiles`: trigger tiles flip in, each with a moving icon (head tips back, sound waves, a bundle lowered) and a "!"

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `tiles` | 1 to 3 `{"icon": "head" \| "sound" \| "down", "text": up to 26, "src": up to 18, "at"}`. |

```json
{"id": "triggers", "type": "triggertiles", "title": "Ano'ng *trigger?*",
 "tiles": [{"icon": "head", "text": "Biglang galaw ng ulo", "src": "AAP", "at": "c0+0.7"}, {"icon": "sound", "text": "Malakas na tunog", "src": "AAP", "at": "c1"}],
 "captions": ["Trigger? Biglang galaw ng ulo,", "malakas na tunog."]}
```

#### `fadecurve`: a month axis (0-6); a curve draws itself, peaks and fades out dashed; pins drop on months; a note chip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `pins` | 1 to 3 `{"month": 0-6, "label": up to 22, "at"}`. |
| `src` | Optional, up to 14 characters. `note` optional, up to 28, at `noteAt`. |

```json
{"id": "when", "type": "fadecurve", "title": "Hanggang *kailan?*", "pins": [{"month": 1, "label": "Peak: first month", "at": "c0+0.4"}],
 "src": "AAP", "note": "Iba-iba ang bawat baby", "noteAt": "c1", "captions": ["Peak sa first month,", "iba-iba lang ang bawat baby."]}
```

#### `swaddlecheck`: the startled baby on a blanket diamond; the corners fold in and she sleeps; checklist rows tick in

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 26 characters. `src` optional, up to 14. |
| `wrapAt` | Optional beat: the corners start folding. |
| `rows` | 1 to 4 `{"text": up to 36, "warn": true for a red stop row, "at"}`. |

```json
{"id": "swaddle", "type": "swaddlecheck", "title": "AAP: pwedeng *swaddle*", "wrapAt": "c0+0.6", "src": "AAP",
 "rows": [{"text": "Laging nakatihaya", "at": "c1"}, {"text": "Stop pag sinusubukan nang gumulong", "warn": true, "at": "c1+1.5"}],
 "captions": ["Sabi ng AAP, pwedeng makatulong ang swaddle.", "Laging nakatihaya. Stop pag sinusubukan na niyang gumulong."]}
```

#### `stoplight`: red flags by a doodle stoplight; the red lamp lights for the "now" tier, the amber lamp for "talk"; rows slide in

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `tiers` | 1 to 2 `{"tone": "now" \| "talk", "label": up to 20, "src": up to 30, "items": 1 to 3 {"text": up to 36, "at"}}`. |

```json
{"id": "flags", "type": "stoplight", "title": "Kailan *mag-alala?*",
 "tiers": [{"tone": "now", "label": "PEDIA AGAD", "src": "Seattle Children's", "items": [{"text": "Paulit-ulit na jerk habang gising", "at": "c1"}]},
           {"tone": "talk", "label": "KAUSAPIN SI PEDIA", "src": "AAP", "items": [{"text": "Iba ang isang side", "at": "c2"}]}],
 "captions": ["Kailan dapat mag-alala?", "Paulit-ulit na jerking habang gising? Pedia agad.", "Iba ang isang side? Kausapin si pedia."]}
```

#### `stamprefs`: "Hindi hula." and MGA PINAGBATAYAN on a library card; a rubber stamp thumps a check on each source; a chip

| Field | Meaning |
| --- | --- |
| `headline` | Optional, up to 30 characters. |
| `checked` | The month the sources were checked, like `"12/2026"`. |
| `refs` | 1 to 6 `{"name": up to 24, "at"}`. `chip` optional, up to 28, at `chipAt`. |

```json
{"id": "sources", "type": "stamprefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026",
 "refs": [{"name": "AAP · HealthyChildren", "at": "c1"}, {"name": "MedlinePlus (NIH)", "at": "c1+0.4"}], "chip": "📌 Links nasa description", "chipAt": "c1+1.2",
 "captions": ["Hindi hula. Research 'to.", "AAP at MedlinePlus. Links nasa description."]}
```

#### `nightlight`: the closing teal card; under it a swaddled baby asleep in a crib by a glowing night lamp, z's and a heart

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters. |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "nightlight", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}],
 "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", "Dad research lang 'to, hindi kapalit ng pedia."]}
```

#### `minutedial`: a stopwatch dial sweeps while a big number and its unit slam in; the ask lands

| Field | Meaning |
| --- | --- |
| `tag` | Optional, up to 22 characters (a coral pill). |
| `big` / `unit` | Up to 6 and 8 characters (`unit` optional), in the dial. |
| `ask` | Up to 26 characters, `*teal*` markup, at `askAt`. |

```json
{"id": "hook", "type": "minutedial", "tag": "TUMMY TIME", "big": "3-5", "unit": "MIN", "ask": "Bakit *ang hirap?*", "askAt": "c1", "captions": [{"say": "Three to five minutes. 'Yan lang ang simula ng tummy time.", "show": "3-5 minutes. 'Yan lang ang simula ng tummy time."}, "Pero bakit ang hirap?"]}
```

#### `matcry`: a play mat from the side; the tummy baby (bow, name tag) drops her face onto the mat and cries; dad scratches his head; a thought chip

| Field | Meaning |
| --- | --- |
| `name` | Up to 12 characters, on a tag under the mat. |
| `cryAt` | Optional beat: her face drops and she cries. |
| `chip` | Optional thought chip, up to 30 characters, at `chipAt`. |

```json
{"id": "kyra", "type": "matcry", "name": "Kyra", "cryAt": "c0+0.8", "chip": "Okay lang ba 'to?", "chipAt": "c1", "captions": ["Pag dinadapa ko si Kyra, subsob ang mukha, iyak agad.", "Okay lang ba 'to? So hinanap ko."]}
```

#### `musclemap`: the tummy baby lifts her head under a watching eye; each part glows as its label lands; a head-shape chip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `parts` | 1 to 3 `{"part": "neck" \| "shoulder" \| "arm", "text": up to 16, "at"}`. |
| `src` | Optional, up to 18. `chip` optional, up to 26 (`chipSrc` up to 24), at `chipAt`. |

```json
{"id": "why", "type": "musclemap", "title": "Bakit *nakadapa?*", "src": "NIH", "parts": [{"part": "neck", "text": "Leeg", "at": "c1+0.2"}, {"part": "shoulder", "text": "Balikat", "at": "c1+0.9"}, {"part": "arm", "text": "Braso", "at": "c1+1.6"}], "chip": "Iwas flat spot sa ulo", "chipSrc": "AAP · NIH · NHS", "chipAt": "c2", "captions": ["Tummy time: nakadapa si baby habang gising, at may nagbabantay.", "Pinapalakas nito ang leeg, balikat at braso niya,", "at nakakatulong para iwas flat spot sa ulo."]}
```

#### `tummyclock`: bars grow like stairs, each with a clock whose hand sweeps; the label on the bar, the text under it; the source

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `steps` | 1 to 3 `{"label": up to 14, "text": up to 30, "at"}`; the last bar is coral. |
| `src` | Optional, up to 18 characters. |

```json
{"id": "howmuch", "type": "tummyclock", "title": "Gaano *katagal?*", "src": "AAP · NIH", "steps": [{"label": "Day 1", "text": "Pag-uwi galing ospital", "at": "c0+0.6"}, {"label": "3-5 min", "text": "2-3 beses sa isang araw", "at": "c1"}, {"label": "15-30 min", "text": "Bawat araw, by 7 weeks", "at": "c2+0.8"}], "captions": ["Sabi ng AAP, pwede nang simulan pag-uwi galing ospital.", {"say": "Two to three times a day, three to five minutes lang muna.", "show": "2-3 beses sa isang araw, 3-5 minutes lang muna."}, {"say": "Dagdagan nang dahan-dahan, hanggang fifteen to thirty minutes a day by seven weeks.", "show": "Dagdagan nang dahan-dahan, hanggang 15-30 minutes a day by 7 weeks."}]}
```

#### `trickgrid`: cards pop into a 2x2 grid, each with a moving doodle (baby on a chest, a rolling towel, a shaking rattle, a sparkling diaper); a note chip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. `note` optional, up to 28, at `noteAt`. |
| `cards` | 1 to 4 `{"icon": "chest" \| "towel" \| "toy" \| "diaper", "text": up to 26, "src": up to 16, "at"}`. |

```json
{"id": "tricks", "type": "trickgrid", "title": "Ayaw *niya?*", "cards": [{"icon": "chest", "text": "Sa dibdib mo, gising ka", "src": "AAP · NHS", "at": "c1"}, {"icon": "towel", "text": "Rolled towel sa arms", "src": "NIH · NHS", "at": "c2"}, {"icon": "toy", "text": "Laruan sa harap niya", "src": "AAP · NIH", "at": "c2+1.4"}, {"icon": "diaper", "text": "After diaper o nap", "src": "AAP · NIH", "at": "c3"}], "note": "May baby na ayaw muna nito", "noteAt": "c0+0.5", "captions": ["Ayaw niya? May mga baby talagang ayaw muna sa simula.", "Subukan sa dibdib mo, basta gising na gising ka.", "Rolled towel sa ilalim ng arms, o laruan sa harap niya.", "Magandang timing: after diaper change o pagkagising."]}
```

#### `awakerule`: the tummy baby on a mat under a watching eye; at `moveAt` she yawns and an arrow swings her into a crib, on her back, asleep; rows tick in

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. `src` optional, up to 18. |
| `moveAt` | Optional beat: the move to the crib. |
| `rows` | 1 to 3 `{"text": up to 32, "at"}`. |

```json
{"id": "safe", "type": "awakerule", "title": "Ang *rule*", "src": "AAP · NIH · NHS", "moveAt": "c1", "rows": [{"text": "Gising si baby", "at": "c0+0.6"}, {"text": "May nakabantay", "at": "c0+1.4"}, {"text": "Antok na? Crib, nakatihaya", "at": "c1+0.4"}], "captions": ["Ang rule: gising siya, at may nakabantay.", "Inaantok na? Ilipat sa crib, nakatihaya. Kahit short nap lang."]}
```

#### `headcheck`: a baby head seen from above tilts side to side; a teal tier card, flag rows slide in, the source; a stamp

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 26 characters. `label` optional, up to 20. |
| `items` | 1 to 3 `{"text": up to 34, "at"}`. |
| `src` | Optional, up to 18. `stamp` optional, up to 22, at `stampAt`. |

```json
{"id": "flags", "type": "headcheck", "title": "Kailan *kakausapin?*", "label": "KAUSAPIN SI PEDIA", "src": "NHS · CDC", "stamp": "Itanong kay pedia", "stampAt": "c3+2", "items": [{"text": "Laging nakatagilid ang ulo", "at": "c1"}, {"text": "Nag-aalala sa hugis ng ulo", "at": "c2"}, {"text": "Hindi maangat ang ulo by 2 months", "at": "c3"}], "captions": ["Kailan kakausapin si pedia?", "Laging nakatagilid ang ulo, o hirap siyang lumingon?", "Nag-aalala ka sa hugis ng ulo?", {"say": "O hindi pa niya naiaangat ang ulo pag nakadapa by two months? Huwag nang maghintay, kausapin si pedia.", "show": "O hindi pa niya naiaangat ang ulo pag nakadapa by 2 months? Huwag nang maghintay, *kausapin si pedia.*"}]}
```

#### `matrefs`: "Hindi hula." and MGA PINAGBATAYAN on a play-mat card; each numbered source rolls in on a coloured square and a check pops; a chip

| Field | Meaning |
| --- | --- |
| `headline` | Optional, up to 30 characters. |
| `checked` | The month the sources were checked, like `"12/2026"`. |
| `refs` | 1 to 6 `{"name": up to 26, "at"}`. `chip` optional, up to 28, at `chipAt`. |

```json
{"id": "sources", "type": "matrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP · HealthyChildren", "at": "c1"}, {"name": "NIH · Safe to Sleep", "at": "c1+0.4"}, {"name": "CDC · Milestones", "at": "c1+0.8"}, {"name": "NHS", "at": "c1+1.2"}], "chip": "📌 Links nasa description", "chipAt": "c1+2", "captions": ["Hindi hula. Research 'to.", "AAP, NIH, CDC at NHS. Links nasa description."]}
```

#### `chesthug`: the closing teal card; under it a dad lying back with the baby on his chest, his chest rising and falling, a heart

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters. |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "chesthug", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `powdermyth`: a powder bottle tilts and puffs clouds over a baby with rash dots; the ask lands; a coral X draws over the bottle and a stamp slams

| Field | Meaning |
| --- | --- |
| `tag` | Optional coral pill, up to 22 characters. |
| `ask` | Up to 24 characters, `*teal*` markup. |
| `stamp` | Optional, up to 16 characters, at `stampAt` (the X draws then). |
| `src` | Optional source line, up to 22 characters. |

```json
{"id": "hook", "type": "powdermyth", "tag": "BUNGANG-ARAW", "ask": "Polbo *agad?*", "stamp": "Hindi pala", "stampAt": "c1+0.4", "src": "NIH · MedlinePlus", "captions": ["Bungang-araw? Polbo agad?", "Sabi ng NIH, hindi nakakatulong ang baby powder dito."]}
```

#### `balotbaby`: a dad holds the baby (bow, name tag) in his arms in a warm room; heat waves rise and sweat rolls off her neck; a thought chip

| Field | Meaning |
| --- | --- |
| `name` | Up to 12 characters, on a tag beside her. |
| `chip` | Optional thought chip, up to 30 characters, at `chipAt`. |

```json
{"id": "kyra", "type": "balotbaby", "name": "Kyra", "chip": "Paano kung magkaroon siya?", "chipAt": "c1", "captions": ["Pag karga ko si Kyra, pawis na pawis ang leeg niya, kahit December.", "Paano kung magka-bungang-araw siya? So hinanap ko."]}
```

#### `sweatpore`: a skin cross-section; sweat climbs the duct, hits a plug and pools; a red bump swells; numbered steps land; a cause chip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `steps` | 1 to 3 `{"text": up to 28, "at"}`: step 1 plugs the pore, step 2 pools the sweat, step 3 raises the bump. |
| `chip` / `chipSrc` | Optional, up to 40 and 20 characters, at `chipAt`. |

```json
{"id": "what", "type": "sweatpore", "title": "Ano ba *'yan?*", "steps": [{"text": "Barado ang sweat glands", "at": "c0+0.6"}, {"text": "Na-trap ang pawis sa skin", "at": "c0+2.2"}, {"text": "Pulang butlig, makati", "at": "c1"}], "chip": "Mainit · maalinsangan · balot na balot", "chipSrc": "AAP · NIH", "chipAt": "c2", "captions": ["Heat rash 'yan: barado ang sweat glands, kaya na-trap ang pawis sa ilalim ng skin.", "Lalabas ang maliliit na pulang butlig, minsan tiny blisters, at pwedeng makati.", "Madalas 'to pag mainit, maalinsangan, o balot na balot si baby."]}
```

#### `rashmap`: a front-facing baby; at each spot's beat red dots pop there and a tag swings in on a leader line; the source; a chip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `spots` | 1 to 5 `{"spot": "neck" \| "chest" \| "back" \| "hairline" \| "diaper", "text": up to 14, "at"}`, each spot once. |
| `src` | Optional, up to 18 characters. |
| `chip` / `chipSrc` | Optional, up to 30 and 20 characters, at `chipAt`. |

```json
{"id": "where", "type": "rashmap", "title": "Saan *lumalabas?*", "src": "AAP", "spots": [{"spot": "neck", "text": "Leeg", "at": "c0+0.6"}, {"spot": "chest", "text": "Dibdib", "at": "c0+1.2"}, {"spot": "diaper", "text": "Diaper", "at": "c0+3.2"}], "chip": "Common sa first few weeks", "chipSrc": "AAP · NHS", "chipAt": "c1", "captions": ["Karaniwan sa leeg, dibdib, at sa may diaper.", "Common 'to sa first few weeks."]}
```

#### `coolkit`: rows slide in, each with a moving doodle (a loose shirt swaying on a hanger, a far fan blowing a soft breeze at a baby, a damp cloth patting dots away)

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters, in a mint box. |
| `rows` | 1 to 3 `{"icon": "shirt" \| "fan" \| "cloth", "text": up to 30, "src": up to 18 (optional), "at"}`. |

```json
{"id": "cool", "type": "coolkit", "title": "Palamigin *si baby*", "rows": [{"icon": "shirt", "text": "Manipis, maluwag na cotton", "src": "AAP · NIH", "at": "c1"}, {"icon": "fan", "text": "Fan na malayo, mahina lang", "src": "NIH · AAP", "at": "c1+2.4"}, {"icon": "cloth", "text": "Basang bimpo, tapos patuyuin", "src": "AAP", "at": "c2"}], "captions": ["Ang gagawin: palamigin si baby.", "Manipis, maluwag na cotton. Fan na malayo, mahinang hangin lang.", "Punasan ng presko at basang bimpo, tapos patuyuin nang mabuti."]}
```

#### `skipshelf`: items drop onto a wooden shelf (powder bottle, cream tube and jar, folded clothes stack); a coral X draws over each and it greys; a why chip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `items` | 1 to 3 `{"icon": "powder" \| "cream" \| "layers", "text": up to 28, "at"}`; the X draws 0.6 s after each lands. |
| `why` / `whySrc` | Optional, up to 30 and 20 characters, at `whyAt`. |

```json
{"id": "skip", "type": "skipshelf", "title": "Iwasan *muna*", "items": [{"icon": "powder", "text": "Polbo", "at": "c0+0.5"}, {"icon": "cream", "text": "Makapal na cream, ointment", "at": "c0+1.3"}, {"icon": "layers", "text": "Patong-patong na damit", "at": "c1"}], "why": "Ointment: nakakabara sa pores", "whySrc": "NIH · AAP", "whyAt": "c0+2.8", "captions": ["Iwas muna sa polbo, at sa makapal na cream o ointment, kasi lalong nababarahan ang pores.", "At huwag patung-patungin ang damit o kumot."]}
```

#### `rashtiers`: a "usually clears" note whose day squares lose their dots; then one or two tier cards (coral, teal) with rows and a source; the tier icons pulse

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `note` / `noteSrc` | Optional, up to 44 and 16 characters, at `noteAt`. |
| `tiers` | 1 or 2 `{"label": up to 20, "tone": "coral" \| "teal", "src": up to 28 (optional), "items": 1 to 4 {"text": up to 38, "at"}}`. |

```json
{"id": "flags", "type": "rashtiers", "title": "Kailan *si pedia?*", "note": "Kadalasan, kusang gumagaling in a few days", "noteSrc": "NHS", "noteAt": "c0", "tiers": [{"label": "PEDIA AGAD", "tone": "coral", "src": "AAP · Seattle Children's", "items": [{"text": "May lagnat", "at": "c1"}]}, {"label": "KAUSAPIN SI PEDIA", "tone": "teal", "src": "AAP · NHS", "items": [{"text": "Hindi sigurado kung bungang-araw", "at": "c2"}]}], "captions": ["Kadalasan, kusa itong gumagaling in a few days.", "Pero pedia agad pag may lagnat.", "Kausapin si pedia pag hindi ka sigurado."]}
```

#### `sampayrefs`: "Hindi hula." headline; a checked tag; two clotheslines; each numbered source drops onto a line, pegged with a clothespin, and swings; a chip

| Field | Meaning |
| --- | --- |
| `headline` | Optional, up to 30 characters. |
| `checked` | The month the sources were checked, `"MM/YYYY"`. |
| `refs` | 1 to 4 `{"name": up to 18, "sub": up to 20 (optional), "at"}`. |
| `chip` | Optional, up to 28 characters, at `chipAt`. |

```json
{"id": "sources", "type": "sampayrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NIH", "sub": "MedlinePlus", "at": "c1+0.5"}], "chip": "📌 Links nasa description", "chipAt": "c1+1.4", "captions": ["Hindi hula. Research 'to.", "AAP at NIH. Links nasa description."]}
```

#### `breezecard`: the closing teal card; under it the baby asleep on her back on a bare crib mattress, a far fan blowing a soft breeze, a heart

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters. |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "breezecard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `diaperpeek`: a diaper on a changing mat wiggles; its front flap folds down on a green smudge, a "?" bounces; the ask; a note chip

| Field | Meaning |
| --- | --- |
| `tag` | Optional pill above the ask, up to 22 characters. |
| `ask` | Up to 22 characters, one line, `*amber*` markup. |
| `openAt` | When the flap folds open (default about a third in). |
| `note` | Optional, up to 26 characters, slams in at `noteAt`. |

```json
{"id": "hook", "type": "diaperpeek", "tag": "PUPU CHECK", "ask": "Green? *Okay lang?*", "openAt": "c0+0.8", "note": "3 kulay ang bantayan", "noteAt": "c1+0.6", "captions": ["Green ang pupu ni baby. Okay lang ba 'yan?", "Kadalasan, oo. Pero may tatlong kulay na dapat bantayan."]}
```

#### `changemat`: a dad (man) at a changing table, the baby (bow, name tag) kicks; a fresh diaper waits; he scratches his head; a "?" and a thought chip

| Field | Meaning |
| --- | --- |
| `name` | The baby's name tag, up to 12 characters. |
| `chip` | Optional thought chip, up to 30 characters, at `chipAt`. |

```json
{"id": "kyra", "type": "changemat", "name": "Kyra", "chip": "Anong kulay ba dapat?", "chipAt": "c1", "captions": ["Habang pinapalitan ko ng diaper si Kyra, napaisip ako.", "Anong kulay ba dapat? So nag-research ako."]}
```

#### `daystrip`: diaper cards joined by arrows; each card's swatch fills with its colour as it lands; a source; a "normal" chip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `steps` | 2 or 3 `{"color": "meconium" \| "yellowgreen" \| "yellow", "label": up to 16 (optional), "text": up to 28, "at"}`. |
| `src` | Optional source line, up to 22 characters. |
| `chip` | Optional, up to 24 characters, at `chipAt`. |

```json
{"id": "days", "type": "daystrip", "title": "Unang *mga araw*", "steps": [{"color": "meconium", "label": "First few days", "text": "Meconium: itim o dark green", "at": "c0+0.6"}, {"color": "yellow", "label": "Tapos", "text": "Yellow", "at": "c1"}], "src": "AAP · CHOP", "chip": "Normal 'yan", "chipAt": "c0+3", "captions": ["First few days, meconium muna. Normal 'yan.", "Tapos nagiging yellow."]}
```

#### `milkpair`: breastfed vs formula cards; a milk drop with a heart drips, a bottle tips; each colour swatch fills; lines land

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `sides` | Exactly 2 `{"icon": "breast" \| "formula", "label": up to 12, "color": "mustard" \| "tan", "lines": 1 or 2 of up to 28, "at"}`. |
| `src` | Optional, up to 22 characters. |

```json
{"id": "feeds", "type": "milkpair", "title": "Depende sa *gatas*", "sides": [{"icon": "breast", "label": "Breastfed", "color": "mustard", "lines": ["Mustard yellow"], "at": "c0"}, {"icon": "formula", "label": "Formula", "color": "tan", "lines": ["Yellow-tan", "Mas firm"], "at": "c1"}], "src": "AAP", "captions": ["Sa breastfed, mustard yellow.", "Sa formula, yellow-tan at mas firm."]}
```

#### `swatchfan`: a paint-swatch fan opens, each colour chip swings out and gets a tick; a source; a note card and a tip chip

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `chips` | 1 to 3 `{"color": "yellow" \| "green" \| "brown", "text": up to 10, "at"}`. |
| `src` | Optional, up to 34 characters. |
| `note` / `noteSrc` | Optional, up to 34 and 20 characters, at `noteAt`. |
| `tip` / `tipSrc` | Optional, up to 30 and 20 characters, at `tipAt`. |

```json
{"id": "normal", "type": "swatchfan", "title": "Lahat *normal*", "chips": [{"color": "yellow", "text": "Yellow", "at": "c0+0.4"}, {"color": "green", "text": "Green", "at": "c0+1.2"}, {"color": "brown", "text": "Brown", "at": "c0+2"}], "src": "AAP · CHOP", "note": "Dark green? Kadalasan bile lang", "noteSrc": "Seattle Children's", "noteAt": "c1", "captions": ["Yellow, green, brown: lahat 'yan normal.", "Ang dark green? Kadalasan, bile lang 'yan."]}
```

#### `alarmswatch`: a coral "PEDIA AGAD" bar with a ringing bell; colour swatches drop in with a "!" and their text; a source; a teal "kausapin si pedia" card

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `label` | Optional bar label, up to 20 characters (default `PEDIA AGAD`). |
| `src` | Optional, up to 24 characters. |
| `swatches` | 1 to 3 `{"color": "red" \| "black" \| "white", "text": up to 30, "at"}`. |
| `talk` / `talkLabel` / `talkSrc` | Optional teal card, up to 34, 20 and 26 characters, at `talkAt`. |

```json
{"id": "flags", "type": "alarmswatch", "title": "Bantayan: *3 kulay*", "src": "AAP · CHOP", "swatches": [{"color": "red", "text": "Pula o may dugo", "at": "c1"}, {"color": "white", "text": "Puti o maputla", "at": "c2"}], "talk": "Biglang nagbago", "talkSrc": "CHOP", "talkAt": "c3", "captions": ["Pedia agad:", "pag pula o may dugo,", "o puti o maputla.", "Kausapin si pedia pag biglang nagbago."]}
```

#### `wipesrefs`: "Hindi hula." and MGA PINAGBATAYAN; a wipes pack's lid pops; each numbered source pulls out like a wipe and lands in the list with a tick; a chip

| Field | Meaning |
| --- | --- |
| `headline` | Optional, up to 30 characters. |
| `checked` | The month the sources were checked, `"MM/YYYY"`. |
| `refs` | 1 to 5 `{"name": up to 18, "sub": up to 20 (optional), "at"}`. |
| `chip` | Optional, up to 28 characters, at `chipAt`. |

```json
{"id": "sources", "type": "wipesrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "CHOP", "sub": "cross-check", "at": "c1+0.5"}], "chip": "📌 Links nasa description", "chipAt": "c1+1.4", "captions": ["Hindi hula. Research 'to.", "AAP at CHOP. Links nasa description."]}
```

#### `cleancard`: the closing teal card; under it the baby on her back in a fresh diaper, kicking happily, sparkles and a heart

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters. |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "cleancard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `stumphook`: the answer first; a tummy with the clamped cord stump, an alcohol bottle leans in, a coral X draws over it and it slides away, a stamp, breeze lines, a note

| Field | Meaning |
| --- | --- |
| `tag` | Optional pill above the ask, up to 22 characters. |
| `ask` | Up to 22 characters, one line, `*amber*` markup. |
| `xAt` | When the X draws and the stamp slams (default about 40% in). |
| `stamp` | Optional, up to 20 characters (default `HINDI NA KAILANGAN`). |
| `note` | Optional, up to 26 characters, slams in at `noteAt`. |

```json
{"id": "hook", "type": "stumphook", "tag": "PUSOD CHECK", "ask": "Alcohol sa *pusod?*", "xAt": "c1", "note": "Tuyo at malinis lang", "noteAt": "c1+1.6", "captions": ["Alcohol sa pusod ni baby, araw-araw?", "Sabi ng AAP, hindi na kailangan."]}
```

#### `cordworry`: a dad (man) leans over the baby (bow, name tag) on her back, a cotton ball shaking over her stump; a sweat drop, a "?" and a thought chip

| Field | Meaning |
| --- | --- |
| `name` | The baby's name tag, up to 12 characters. |
| `chip` | Optional thought chip, up to 30 characters, at `chipAt`. |

```json
{"id": "kyra", "type": "cordworry", "name": "Kyra", "chip": "Paano ba 'to aalagaan?", "chipAt": "c1", "captions": ["Noong first week ni Kyra, kinakabahan ako.", "Kaya nag-research ako."]}
```

#### `airfold`: the tummy and diaper; the diaper's front folds down below the stump, breeze lines blow; rows tick in, each with its source

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `rows` | 1 to 3 `{"text": up to 30, "src": up to 26 (optional), "at"}`; the diaper folds at the second row. |

```json
{"id": "dry", "type": "airfold", "title": "Tuyo at *mahanginan*", "rows": [{"text": "Tuyo at malinis lang", "src": "AAP", "at": "c0"}, {"text": "Tiklupin pababa ang diaper", "src": "AAP", "at": "c1"}], "captions": ["Tuyo at malinis lang.", "Tiklupin pababa ang diaper."]}
```

#### `spongebath`: tip cards drop in with moving doodles (a sponge squeezed over a basin, a swab dabbing, a hand that gets a coral X); a source

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `tips` | 1 to 3 `{"icon": "basin" \| "swab" \| "hand", "text": up to 32, "at"}`. |
| `src` | Optional, up to 26 characters. |

```json
{"id": "clean", "type": "spongebath", "title": "Ligo at *linis*", "tips": [{"icon": "basin", "text": "Sponge bath muna", "at": "c0"}, {"icon": "hand", "text": "Huwag hilahin", "at": "c1"}], "src": "AAP · NIH", "captions": ["Sponge bath muna.", "At huwag hilahin."]}
```

#### `stumpdays`: a ruler draws itself, a little tummy slides from mark to mark while the stump shrinks, then it drops off and a heart pops; a source; a note card

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `marks` | 2 or 3 `{"label": up to 10, "text": up to 22, "at"}`. |
| `src` | Optional, up to 26 characters. |
| `note` / `noteSrc` | Optional, up to 34 and 26 characters, at `noteAt`. |

```json
{"id": "days", "type": "stumpdays", "title": "Kailan *matatanggal?*", "marks": [{"label": "Week 1", "text": "Natutuyo", "at": "c0"}, {"label": "1–3 weeks", "text": "Kusang natatanggal", "at": "c1"}], "src": "AAP", "note": "Konting patak ng dugo? Normal", "noteSrc": "AAP", "noteAt": "c2", "captions": ["Natutuyo siya.", "Kusang natatanggal.", "Konting patak ng dugo? Normal."]}
```

#### `navelalarm`: a coral "PEDIA AGAD" bar with a flashing siren; rows slide in with moving icons; a source; a teal "kausapin si pedia" card

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `label` | Optional bar label, up to 20 characters (default `PEDIA AGAD`). |
| `rows` | 1 to 5 `{"icon": "blood" \| "red" \| "smell" \| "cry" \| "sleepy", "text": up to 30, "at"}`. |
| `src` | Optional, up to 26 characters. |
| `talk` / `talkLabel` / `talkSrc` | Optional teal card, up to 40, 20 and 26 characters, at `talkAt`. |

```json
{"id": "flags", "type": "navelalarm", "title": "*Bantayan*", "rows": [{"icon": "blood", "text": "Tuloy-tuloy ang dugo", "at": "c0"}, {"icon": "red", "text": "Namumula ang balat sa paligid", "at": "c1"}], "src": "AAP", "talk": "Nag-aalala ka", "talkSrc": "Seattle Children's", "talkAt": "c2", "captions": ["Pedia agad pag tuloy-tuloy ang dugo,", "o namumula ang balat sa paligid.", "Kausapin si pedia pag nag-aalala ka."]}
```

#### `kitrefs`: "Hindi hula." and MGA PINAGBATAYAN; a first-aid kit's lid lifts, each numbered source rises out of it into the list with a tick; a chip

| Field | Meaning |
| --- | --- |
| `headline` | Optional, up to 30 characters. |
| `checked` | The month the sources were checked, `"MM/YYYY"`. |
| `refs` | 1 to 5 `{"name": up to 18, "sub": up to 20 (optional), "at"}`. |
| `chip` | Optional, up to 28 characters, at `chipAt`. |

```json
{"id": "sources", "type": "kitrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.5"}], "chip": "📌 Links nasa description", "chipAt": "c1+1.4", "captions": ["Hindi hula. Research 'to.", "AAP at NHS. Links nasa description."]}
```

#### `navelcard`: the closing teal card; under it the baby (bow) on her back with a healed belly button, kicking softly, a heart and sparkles

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters. |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "navelcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `toothmyth`: the myth hook: a baby face with a thermometer in her mouth and a tooth with a "?"; a coral X, the thermometer drops, a stamp slams, a note

| Field | Meaning |
| --- | --- |
| `tag` | Optional, up to 22 characters. |
| `ask` | Up to 24 characters, `*amber*` markup. |
| `xAt` | When the X draws over the thermometer. |
| `stamp` | Optional, up to 14 characters (default MYTH). |
| `note` | Optional, up to 30 characters, at `noteAt`. |

```json
{"id": "hook", "type": "toothmyth", "tag": "TEETHING CHECK", "ask": "Ngipin = *lagnat?*", "xAt": "c0+1.4", "stamp": "MYTH", "note": "Ayon sa AAP at NIH", "noteAt": "c1+0.8", "captions": ["Lagnat kasi nagngingipin? That's a myth.", "AAP and NIH both say: teething does not cause fever or diarrhea."]}
```

#### `droolbib`: a dad (man) holds the baby (bow, name tag, bib) upright; drool drops fall onto her bib, a wet spot grows, a Lola chip

| Field | Meaning |
| --- | --- |
| `name` | Up to 12 characters, on the baby's name tag. |
| `chip` | Optional, up to 32 characters, at `chipAt` (prefixed 👵). |

```json
{"id": "kyra", "type": "droolbib", "name": "Kyra", "chip": "Lola: \"Teething na 'yan!\"", "chipAt": "c1", "captions": ["Kyra is two months old, and she's drooling nonstop.", "Sabi ni Lola, teething na raw. So I looked it up."]}
```

#### `toothtime`: a baby face over a gum close-up; drool drips, the first tooth pushes up with a sparkle, a "?" wobbles; mark cards stack in

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `marks` | 2 or 3 `{"label": up to 12, "text": up to 26, "at"}`. |
| `src` | Optional source line, up to 26 characters. |

```json
{"id": "when", "type": "toothtime", "title": "*First tooth*: kailan?", "marks": [{"label": "Bago pa", "text": "Puwedeng mauna ang laway", "at": "c0+0.3"}, {"label": "~6 months", "text": "Kadalasan, first tooth", "at": "c1"}, {"label": "Iba-iba", "text": "May maaga, may late", "at": "c2"}], "src": "AAP · NIH · NHS", "captions": ["First: drooling can start even before teething begins.", "Most babies get their first tooth around six months.", "Pero iba-iba: some get it earlier, some later."]}
```

#### `nocause`: a tooth with a dashed arrow to each card (thermometer, diaper); the arrow snaps and a coral X draws; labels, a source, a note

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `items` | 1 or 2 `{"icon": fever or diarrhea, "text": up to 14, "at"}`. |
| `src` | Optional, up to 26 characters. |
| `note` | Optional, up to 34 characters, at `noteAt`. |

```json
{"id": "myth", "type": "nocause", "title": "Ang *myth*", "items": [{"icon": "fever", "text": "Lagnat", "at": "c0+0.4"}, {"icon": "diarrhea", "text": "Pagtatae", "at": "c0+1.6"}], "src": "AAP · NIH", "note": "May lagnat? Huwag isisi sa ngipin", "noteAt": "c1", "captions": ["Second, the rule: fever and diarrhea are not teething signs.", "So kung meron, huwag isisi agad sa ngipin."]}
```

#### `gumsigns`: a big baby face chewing her fist, drool dripping, cheeks glowing; sign chips pop in under her

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `signs` | 2 to 5 `{"text": up to 22, "at"}`. |
| `src` | Optional, up to 26 characters. |

```json
{"id": "signs", "type": "gumsigns", "title": "Totoong *signs*", "signs": [{"text": "Laway nang laway", "at": "c0+0.3"}, {"text": "Ngatngat sa kahit ano", "at": "c0+1.6"}, {"text": "Namamagang gilagid", "at": "c1"}, {"text": "Iritable", "at": "c1+1.3"}, {"text": "Hirap matulog", "at": "c1+2.3"}], "src": "AAP · NIH · NHS", "captions": ["The real signs: more drool, and chewing on everything.", "Swollen, tender gums, more fussy, and some trouble sleeping."]}
```

#### `coolring`: tip cards drop in with moving doodles: a clean finger on a gum, a teething ring into the fridge, a cloth wiping drool, a necklace crossed out

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `tips` | 1 to 4 `{"icon": finger, ring, cloth or necklace, "text": up to 32, "at"}`. |
| `src` | Optional, up to 26 characters. |

```json
{"id": "help", "type": "coolring", "title": "Paano *tulungan?*", "tips": [{"icon": "finger", "text": "Hugas-kamay, hilutin ang gilagid", "at": "c0+0.3"}, {"icon": "ring", "text": "Ring: pinalamig, hindi frozen", "at": "c1"}, {"icon": "cloth", "text": "Punasan ang laway", "at": "c2"}, {"icon": "necklace", "text": "Teething necklace? Huwag", "at": "c3"}], "src": "AAP · NIH · NHS", "captions": ["Third: wash your hands, then gently rub her gums with a clean finger.", "Give a firm rubber teething ring, cooled in the fridge, never frozen.", "Wipe the drool para iwas rash.", "And skip teething necklaces: choking and strangulation risk."]}
```

#### `toothalarm`: a coral PEDIA AGAD bar with a ringing phone; rows with moving icons (thermometer, diaper, crying face); a teal kausapin si pedia card

| Field | Meaning |
| --- | --- |
| `title` | Optional, up to 24 characters. |
| `label` | Optional, up to 20 characters (default PEDIA AGAD). |
| `rows` | 1 to 4 `{"icon": fever, diarrhea or cry, "text": up to 30, "at"}`. |
| `src` | Optional, up to 26 characters. |
| `talk`, `talkLabel`, `talkSrc` | Optional teal card: up to 40, 20 and 26 characters, at `talkAt`. |

```json
{"id": "flags", "type": "toothalarm", "title": "*Bantayan*", "label": "PEDIA AGAD", "rows": [{"icon": "fever", "text": "May lagnat", "at": "c0+0.5"}, {"icon": "diarrhea", "text": "May pagtatae", "at": "c0+1.5"}, {"icon": "cry", "text": "Iyak nang iyak, higit sa dati", "at": "c1"}], "src": "AAP · NIH", "talk": "Sintomas na ikinababahala mo", "talkLabel": "KAUSAPIN SI PEDIA", "talkSrc": "NHS · NIH", "talkAt": "c2", "captions": ["Pedia agad if she has a fever or diarrhea,", "or she's crying more, and more often, than usual.", "And kausapin si pedia about any symptom that worries you."]}
```

#### `toothrefs`: "Hindi hula." and MGA PINAGBATAYAN; a toothbrush cup whose brushes pop up as each numbered source slides in with a tick; a chip

| Field | Meaning |
| --- | --- |
| `headline` | Optional, up to 30 characters. |
| `checked` | The month the sources were checked, `"MM/YYYY"`. |
| `refs` | 1 to 5 `{"name": up to 18, "sub": up to 20 (optional), "at"}`. |
| `chip` | Optional, up to 28 characters, at `chipAt`. |

```json
{"id": "sources", "type": "toothrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NIH", "sub": "MedlinePlus", "at": "c1+0.5"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+1"}], "chip": "📌 Links nasa description", "chipAt": "c1+1.8", "captions": ["Hindi hula. Research 'to.", "AAP, NIH and NHS. Links nasa description."]}
```

#### `smilecard`: the closing teal card; under it the baby gives a big gummy smile, cheeks glow, hearts float up

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters. |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "smilecard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `eyeq`: question hook: a tag, the ask, big googly eyes drift into a cross and back, a "?" bobs, a label, a note

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters, optional. |
| `ask` | Up to 24, `*teal*` markup. |
| `label` | Up to 30, optional. |
| `note` | Up to 32, optional; slams at `noteAt`. |

```json
{"id": "hook", "type": "eyeq", "tag": "EYE CHECK", "ask": "Duling ba *si baby?*", "label": "Madalas na tawag: duling", "note": "Kadalasan, normal sa simula", "noteAt": "c1", "captions": ["Napansin mo bang nagdu-duling minsan ang newborn mo?", "Kadalasan, normal 'yan. Pero alamin ang three things."]}
```

#### `crossnap`: a living room by a lamp, a mom (woman) with a "?" bubble beside a dad (man) holding the baby whose eyes cross for a moment, a magnifier

| Field | Meaning |
| --- | --- |
| `name` | The baby's name tag, up to 12. |
| `chip` | Mom's line, up to 32, at `chipAt`. |
| `stop` | The dad's chip, up to 28, at `stopAt`. |

```json
{"id": "kyra", "type": "crossnap", "name": "Kyra", "chip": "Mommy: \"Duling ba siya?\"", "chipAt": "c1", "stop": "Teka, research muna", "stopAt": "c1+1.6", "captions": ["Karga ko si Kyra, biglang nag-cross ang eyes niya.", "Tanong ni misis, duling ba siya? So nag-research ako."]}
```

#### `eyelearn`: two eyes wobble out of line over a month ruler that fills, then line up on a star; step chips tick in

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `steps` | 1 to 3 `{"text", "at"}`, text up to 30. |
| `src` | Up to 40, optional. |

```json
{"id": "normal", "type": "eyelearn", "title": "Normal sa *simula*", "steps": [{"text": "Paminsan-minsang nagku-cross", "at": "c0+1"}, {"text": "Natututo pang sabay ang mata", "at": "c1"}, {"text": "Dapat kumokonti by 2–3 months", "at": "c2"}], "src": "AAP · AboutKidsHealth · NHS", "captions": ["First: sa first few months, normal ang paminsan-minsang pag-cross ng eyes.", "Natututo pa si baby gamitin ang dalawang mata nang sabay.", "AAP says dapat nawawala na 'yan by two to three months."]}
```

#### `foldpeek`: a baby face with a wide nose bridge and skin folds looks cross-eyed; a magnifier lifts the folds to show straight eyes

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `look` | The before tag, up to 20. |
| `real` | The after tag, up to 20, at `realAt`. |
| `why` | Up to 34, optional, at `whyAt`. |
| `src` | Up to 44, optional. |

```json
{"id": "folds", "type": "foldpeek", "title": "Minsan, *mukha* lang", "look": "Mukhang duling", "real": "Diretso pala", "realAt": "c1", "why": "Malapad na ilong + skin folds", "whyAt": "c1+1.6", "src": "AAP · AboutKidsHealth · Cleveland Clinic", "captions": ["Second: minsan, mukhang duling lang.", "Wide nose bridge o skin folds can make straight eyes look crossed.", "Habang lumalaki si baby, karaniwang nawawala 'yan."]}
```

#### `whycheck`: two eyes send signals to a doodle brain, one turns and its signal fades; an hourglass gets an X; numbered rows flip in

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `rows` | 1 to 3 `{"text", "at"}`, text up to 40. |
| `src` | Up to 30, optional. |

```json
{"id": "why", "type": "whycheck", "title": "Bakit *hindi* hintayin?", "rows": [{"text": "Totoong duling: malabong kusang mawala", "at": "c0+1"}, {"text": "Puwedeng mag-lazy eye", "at": "c1"}, {"text": "Mas maaga ma-check, mas maganda", "at": "c2"}], "src": "NHS · MedlinePlus · AAP", "captions": ["Third: ang totoong duling, unlikely mawala nang kusa.", "Puwedeng i-ignore ng brain ang isang mata. Tawag diyan, lazy eye.", "Mas maaga, mas maganda. Chine-check ni pedia ito sa well-baby visits."]}
```

#### `eyealarm`: red flags: a teal bar with a blinking eye, rows with moving icons (`cal`, `eyes`, `toy`), a source, a red card

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `label` | The bar, up to 20 (default KAUSAPIN SI PEDIA). |
| `rows` | 1 to 3 `{"icon", "text", "at"}`, text up to 36. |
| `src` | Up to 26, optional. |
| `er / erLabel / erSrc` | The red card, up to 40 / 20 / 26, at `erAt`. |

```json
{"id": "flags", "type": "eyealarm", "title": "Kailan *si pedia?*", "label": "KAUSAPIN SI PEDIA", "rows": [{"icon": "cal", "text": "Duling pa rin after 3 months", "at": "c0+1"}, {"icon": "eyes", "text": "Laging duling, kahit anong edad", "at": "c1"}, {"icon": "toy", "text": "3 months, 'di sinusundan ang laruan", "at": "c1+1.8"}], "src": "NHS · AAP", "er": "Puti o grayish na kulay sa pupil", "erLabel": "PEDIA AGAD", "erSrc": "AAP · AboutKidsHealth", "erAt": "c2", "captions": ["Kausapin si pedia: duling after three months, kahit paminsan-minsan,", "laging duling, o by three months, 'di sumusunod sa gumagalaw na laruan.", "White or grayish na kulay sa pupil? Pedia agad."]}
```

#### `eyerefs`: sources: an eye chart whose rows light up as each numbered source slides in with a tick, a chip

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 5 `{"name", "sub", "at"}`, name up to 18, sub up to 20. |
| `chip` | Up to 28, optional, at `chipAt`. |

```json
{"id": "sources", "type": "eyerefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.5"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+1"}, {"name": "AboutKidsHealth", "sub": "cross-check", "at": "c1+1.5"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+2"}], "chip": "📌 Links nasa description", "chipAt": "c1+2.6", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, MedlinePlus, plus two hospital cross-checks. Links nasa description."]}
```

#### `peekcard`: the closing teal card; the baby peeks over a blanket, her eyes follow a little star together, she blinks

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "peekcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `spotq`: question hook: a tag, the ask, a baby's head from the top with a soft spot that beats while a hand reaches in and pulls back, a label, a note

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters, optional. |
| `ask` | Up to 24, `*teal*` markup. |
| `label` | Up to 30, optional. |
| `note` | Up to 32, optional; slams at `noteAt`. |

```json
{"id": "hook", "type": "spotq", "tag": "SOFT SPOT CHECK", "ask": "Bunbunan *ni baby?*", "label": "Madalas na tawag: bunbunan", "note": "Kadalasan, normal 'yan", "noteAt": "c1", "captions": ["May malambot na part sa ulo ni baby, at takot kang hawakan?", "Bunbunan ang madalas na tawag diyan. Here are three things to know."]}
```

#### `chestnap`: a couch at night, a dad (man) with the baby asleep on his chest, her soft spot beating, z's, a mom (woman) with a "!" bubble, a magnifier

| Field | Meaning |
| --- | --- |
| `name` | The baby's name tag, up to 12. |
| `chip` | Mom's line, up to 32, at `chipAt`. |
| `stop` | The dad's chip, up to 28, at `stopAt`. |

```json
{"id": "kyra", "type": "chestnap", "name": "Kyra", "chip": "Mommy: \"Normal ba 'yan?\"", "chipAt": "c1", "stop": "Teka, research muna", "stopAt": "c1+1.6", "captions": ["Tulog si Kyra sa chest ko, tapos parang tumitibok ang bunbunan niya.", "Kinabahan si misis, normal ba 'yan? So nag-research ako."]}
```

#### `skullmap`: a top-down head map: front and back spots get labels, growth arrows push out, a shield lands; rows with diamond numbers

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 3 `{"text", "at"}`, text up to 34. |
| `src` | Up to 40, optional. |

```json
{"id": "map", "type": "skullmap", "title": "Dalawa ang *soft spot*", "rows": [{"text": "Isa sa harap, isa sa likod", "at": "c0+1"}, {"text": "Space para lumaki ang brain", "at": "c1"}, {"text": "May skin at matibay na membrane", "at": "c2"}], "src": "AAP · Cleveland Clinic", "captions": ["First: dalawa sila. Malaki sa harap, maliit sa likod.", "Normal gaps 'yan para mabilis lumaki ang brain ni baby this first year.", "May skin at tough membrane sa ibabaw, kaya safe ang gentle na hawak."]}
```

#### `pulsefeel`: a side-profile head whose soft spot beats with a heart and a heartbeat line; it bumps up at `bulgeAt` (crying, lying back) and settles at `backAt`

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 3 `{"text", "at"}`, text up to 36. |
| `bulgeAt / backAt` | Optional beats. |
| `src` | Up to 40, optional. |

```json
{"id": "pulse", "type": "pulsefeel", "title": "Normal ang *tibok*", "rows": [{"text": "Tibok = heartbeat lang", "at": "c0+1"}, {"text": "Firm, flat o konting palubog", "at": "c1"}, {"text": "Umbok pag iyak, babalik pag kalmado", "at": "c2"}], "bulgeAt": "c2", "backAt": "c2+2", "src": "AAP · MedlinePlus", "captions": ["Second: normal ang pagtibok. Sumasabay lang 'yan sa heartbeat ni baby.", "Pag hinawakan, dapat firm, at flat o konting palubog lang.", "Puwedeng umumbok pag umiiyak o nakahiga, pero dapat bumalik pag kalmado at upright."]}
```

#### `spotclose`: a month ruler (0 to 24) fills; each card's band is shaded and its soft-spot mark shrinks as the fill passes; labeled cards land

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `cards` | 1 to 2 `{"label", "text", "band": [from, to], "at"}`, label up to 14, text up to 26, band in months 0 to 24. |
| `src` | Up to 40, optional. |

```json
{"id": "close", "type": "spotclose", "title": "Nagsasara *rin* sila", "cards": [{"label": "LIKOD", "text": "First few months", "band": [1, 3], "at": "c0+1.5"}, {"label": "HARAP", "text": "7 to 19 months", "band": [7, 19], "at": "c1"}], "src": "MedlinePlus · Cleveland Clinic", "captions": ["Third: nagsasara rin sila. Ang sa likod, within the first few months.", "Ang sa harap, kadalasan between seven and nineteen months."]}
```

#### `domealarm`: red flags: an amber bar with a beating siren dot, rows with moving icons (`dip`, `diaper`, `lips`), a source, a red emergency card

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `label` | The bar, up to 20 (default PEDIA AGAD). |
| `rows` | 1 to 3 `{"icon", "text", "at"}`, text up to 34. |
| `src` | Up to 30, optional. |
| `er / erLabel / erSrc` | The red card, up to 48 / 20 / 30, at `erAt` (default label EMERGENCY AGAD). |

```json
{"id": "flags", "type": "domealarm", "title": "Kailan *pedia agad?*", "label": "PEDIA AGAD", "rows": [{"icon": "dip", "text": "Halatang lubog ang bunbunan", "at": "c0+0.6"}, {"icon": "diaper", "text": "+ kaunti ang wet diapers o luha", "at": "c1"}, {"icon": "lips", "text": "+ tuyo ang labi o bibig", "at": "c1+1.8"}], "src": "MedlinePlus · NHS · Cleveland", "er": "Umbok kahit kalmado, o hirap gisingin", "erLabel": "EMERGENCY AGAD", "erSrc": "MedlinePlus · NHS", "erAt": "c2", "captions": ["Halatang lubog ang bunbunan? Pedia agad,", "lalo na kung kaunti ang wet diapers o luha, o tuyo ang labi.", "Umbok pa rin kahit kalmado at upright, o hirap gisingin si baby? Emergency agad."]}
```

#### `bonnetrefs`: sources: a knit bonnet whose stripes fill with colour as each numbered source slides in with a tick, a chip

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 5 `{"name", "sub", "at"}`, name up to 18, sub up to 20. |
| `chip` | Up to 28, optional, at `chipAt`. |

```json
{"id": "sources", "type": "bonnetrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+0.6"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+1.2"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+1.8"}], "chip": "📌 Links nasa description", "chipAt": "c1+2.6", "captions": ["Hindi hula. Research 'to.", "AAP, MedlinePlus, NHS, plus Cleveland Clinic as cross-check. Links nasa description."]}
```

#### `palmcard`: the closing teal card; the baby sleeps while a dad's palm rests on her head and strokes slowly

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "palmcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- ep215 components -->
#### `breathq`: question hook: a tag, the ask, a sleeping baby whose belly rises with a breath line on a monitor that pauses (a "?" pops) and bursts, a label, a note

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters, optional. |
| `ask` | Up to 24, `*teal*` markup. |
| `label` | Up to 30, optional. |
| `note` | Up to 32, optional; slams at `noteAt`. |

```json
{"id": "hook", "type": "breathq", "tag": "HINGA CHECK", "ask": "Huminto ang *hinga?*", "label": "Tulog si baby, tapos...", "note": "Kadalasan, normal 'yan", "noteAt": "c1", "captions": ["Tulog si baby, tapos biglang huminto ang hinga niya?", "Tapos biglang bumilis? Kadalasan, normal 'yan. Three things to know."]}
```

#### `cribwatch`: a dark nursery: a dad (man) leans over the crib with a phone light, the baby breathes in her sleep, a wall clock, a "?!" bubble

| Field | Meaning |
| --- | --- |
| `name` | The baby's name tag, up to 12. |
| `clock` | Up to 8, optional, under the wall clock. |
| `chip` | The dad's line, up to 32, at `chipAt`. |
| `stop` | A chip, up to 28, at `stopAt`. |

```json
{"id": "kyra", "type": "cribwatch", "name": "Kyra", "clock": "2:00 AM", "chip": "Dad: \"Bakit huminto?!\"", "chipAt": "c0+2", "stop": "Teka, research muna", "stopAt": "c1+1.4", "captions": [{"say": "Two AM, binabantayan ko si Kyra. Huminto ang hinga niya ng ilang seconds,", "show": "2 AM, binabantayan ko si Kyra. Huminto ang hinga niya ng ilang seconds,"}, "tapos hingal-hingal. Kinabahan ako, so nag-research ako."]}
```

#### `pausewave`: a breathing chart: regular bumps, a flat pause under a bracket while a stopwatch sweeps, a burst of quick bumps, a face swatch with a tick

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `pause` | The bracket label, up to 12, optional. |
| `rows` | 1 to 3 `{"text", "at"}`, text up to 34. The first row starts the pause (5 s stopwatch), the second the burst, the third the face tick. |
| `src` | Up to 40, optional. |

```json
{"id": "pause", "type": "pausewave", "title": "Periodic *breathing*", "pause": "5-10 sec", "rows": [{"text": "Hinto ng 5 to 10 seconds", "at": "c1"}, {"text": "Tapos burst ng mabilis na hinga", "at": "c2"}, {"text": "Same ang kulay ng balat", "at": "c3"}], "src": "AAP · Cleveland Clinic", "captions": ["First: may pangalan 'yan, periodic breathing.", "Habang tulog, puwedeng huminto ang hinga ng five to ten seconds,", "tapos may burst ng mabilis na hinga, then regular ulit.", "Hindi nagbabago ang kulay niya. Kadalasan, nawawala by around six months."]}
```

#### `noisecheck`: normal noises: tiles flip in, each with a moving doodle (gurgle, sniff, sneeze, yawn) and a NORMAL tick

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `tiles` | 2 to 4 `{"icon", "text", "at"}`: icon `gurgle`, `sniff`, `sneeze` or `yawn`, text up to 22. |
| `src` | Up to 40, optional. |

```json
{"id": "noise", "type": "noisecheck", "title": "Normal din ang *ingay*", "tiles": [{"icon": "gurgle", "text": "Gurgle", "at": "c1"}, {"icon": "sniff", "text": "Singhot", "at": "c1+1.6"}, {"icon": "sneeze", "text": "Bahing", "at": "c2"}, {"icon": "yawn", "text": "Hikab", "at": "c2+1.8"}], "src": "AAP", "captions": ["Second: normal din ang mga ingay.", "Gurgle galing sa laway o gatas, singhot dahil sa tuyong sipon,", "bahing para luminis ang ilong, pati hikab at buntong-hininga."]}
```

#### `calmcheck`: how to check: a magnifier stops on the baby's lips (tick), an hourglass flips, a phone rings; numbered rows

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 3 `{"text", "at"}`, text up to 34 (row 2 starts the hourglass, row 3 the phone). |
| `src` | Up to 40, optional. |

```json
{"id": "check", "type": "calmcheck", "title": "Paano mag-*check?*", "rows": [{"text": "Tingnan ang labi at mukha", "at": "c1"}, {"text": "Mabilis? Bumabagal in ~1 minute", "at": "c2"}, {"text": "Parang mali? Tawagan si pedia", "at": "c3"}], "src": "AAP · Cleveland Clinic", "captions": ["Third: paano mag-check nang kalmado?", "Tingnan ang labi at mukha, dapat same ang kulay.", "Ang mabilis na hinga, dapat bumabagal ulit within a minute or so.", "Pag parang hindi tama ang hinga niya, trust your gut, tawagan si pedia."]}
```

#### `lungalarm`: red flags: a red EMERGENCY AGAD bar with a flashing siren, rows with moving icons, an amber "kausapin si pedia" card

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `label` | Up to 20, optional (default EMERGENCY AGAD). |
| `rows` | 1 to 4 `{"icon", "text", "at"}`: icon `pause`, `blue`, `work` or `wake`, text up to 32. |
| `src` | Up to 34, optional. |
| `note / noteLabel / noteSrc` | The amber card: up to 40 / 22 / 30, optional, at `noteAt`. |

```json
{"id": "flags", "type": "lungalarm", "title": "Kailan *emergency?*", "label": "EMERGENCY AGAD", "rows": [{"icon": "pause", "text": "Hinto nang lampas 10 seconds", "at": "c0+0.4"}, {"icon": "blue", "text": "Blue o gray ang labi o mukha", "at": "c0+2.4"}, {"icon": "work", "text": "Hirap, sobrang bilis, umuungol", "at": "c1"}, {"icon": "wake", "text": "Hirap gisingin", "at": "c1+2.6"}], "src": "AAP · NHS · Cleveland Clinic", "note": "May pause pa rin after 6 months", "noteLabel": "KAUSAPIN SI PEDIA", "noteSrc": "Cleveland Clinic", "noteAt": "c2", "captions": ["Huminto nang lampas ten seconds? Blue o gray ang labi o mukha?", "Hirap o sobrang bilis huminga, umuungol, o hirap gisingin? Emergency agad.", "At kung may periodic breathing pa rin after six months, sabihin kay pedia."]}
```

#### `mobilerefs`: the sources scene: a crib mobile whose hanging shapes light up per numbered source

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 5 `{"name", "sub", "at"}`, name up to 18, sub up to 20. |
| `chip` | Up to 28, optional, at `chipAt`. |

```json
{"id": "sources", "type": "mobilerefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.6"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+1.2"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+1.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, MedlinePlus, plus Cleveland Clinic as cross-check.", "Links nasa description."]}
```

#### `breathcard`: the closing teal card; the baby sleeps on her back under a blanket that rises and falls, breath puffs

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "breathcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- ep216 components -->
#### `flatq`: myth hook: a tag, the ask, a baby's head on a donut pillow that wobbles, a bobbing "?", a label, a note

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters, optional. |
| `ask` | Up to 24, `*teal*` markup. |
| `label` | Up to 30, optional. |
| `note` | Up to 30, optional; slams at `noteAt`. |

```json
{"id": "hook", "type": "flatq", "tag": "ULO CHECK", "ask": "Unan na may *butas?*", "label": "Para hindi ma-flat ang ulo?", "note": "AAP: hindi safe 'yan", "noteAt": "c1", "captions": ["Unan na may butas, para hindi ma-flat ang ulo ni baby?", "Ayon sa AAP, hindi safe 'yan. Here's what works."]}
```

#### `crownpat`: the dad moment: a dad (man) rocks the baby and pats the back of her head (a flat line glows), Lola (woman) holds up a donut pillow

| Field | Meaning |
| --- | --- |
| `name` | The baby's name tag, up to 12. |
| `chip` | Lola's line, up to 32, at `chipAt` (Lola steps in just before). |
| `stop` | A chip, up to 28, at `stopAt`. |

```json
{"id": "kyra", "type": "crownpat", "name": "Kyra", "chip": "Lola: \"Bili tayo ng unan!\"", "chipAt": "c1", "stop": "Teka, research muna", "stopAt": "c1+2", "captions": ["Habang hinehele ko si Kyra, napansin ko, medyo flat ang likod ng ulo niya.", "Sabi ni Lola, bili tayo ng unan. So nag-research muna ako."]}
```

#### `platemap`: why it flattens: skull plates seen from above draw their seams, a head on a mattress flattens and glows, a brain gets a tick

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 3 `{"text", "at"}`, text up to 34. The first row draws the seams, the second shows the mattress head, the third the brain tick. |
| `src` | Up to 40, optional. |

```json
{"id": "why", "type": "platemap", "title": "Bakit *nafa-flat?*", "rows": [{"text": "Malambot pa ang bungo", "at": "c0+0.8"}, {"text": "Same spot, laging nakadiin", "at": "c1"}, {"text": "Common. Hindi apektado ang utak", "at": "c2"}], "src": "AAP · NHS · Cleveland Clinic", "captions": ["First: malambot pa ang bungo ni baby, hindi pa dikit ang mga plates.", "Pag laging same spot ang nakadiin sa kutson, puwedeng ma-flat.", "Common 'yan sa mga baby, at hindi apektado ang utak o development.", "Kadalasan, kusang gumaganda habang lumalaki siya."]}
```

#### `pillowx`: the pillow myth: a donut pillow drops in, a red X draws across it, a stamp slams, a bare crib with the baby on her back gets a tick

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `stamp` | Up to 14, optional; slams at `stampAt` (the X draws 0.5 s before). |
| `rows` | 1 to 3 `{"text", "at"}`, text up to 34; the first row gets a red ✕, the rest a green ✓. The second row shows the crib. |
| `src` | Up to 40, optional. |

```json
{"id": "pillow", "type": "pillowx", "title": "Ang *unan?*", "stamp": "HINDI SAFE", "stampAt": "c0+1.6", "rows": [{"text": "Head-shaping pillow: hindi safe", "at": "c1"}, {"text": "Walang unan o malambot sa crib", "at": "c2"}, {"text": "Laging nakatihaya sa tulog", "at": "c3"}], "src": "AAP (FDA) · NHS", "captions": ["Second: ang unan na may butas? Hindi safe, sabi ng AAP,", "at ayon sa FDA, walang ebidensya na gumagana ang head-shaping pillows.", "Sa crib, walang unan o malambot na gamit, delikado sa paghinga.", "At laging nakatihaya si baby sa bawat tulog."]}
```

#### `turnweek`: what works: tiles pop in with moving doodles (crib-end swap, tummy time, held upright, a car seat timer), an amber note

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `tiles` | 2 to 4 `{"icon", "text", "at"}`: icon `swap`, `tummy`, `hold` or `seat`, text up to 24. |
| `note` | Up to 32, optional; slams at `noteAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "prevent", "type": "turnweek", "title": "Ano ang *gumagana?*", "tiles": [{"icon": "swap", "text": "Palit-direksyon sa crib", "at": "c0+1"}, {"icon": "tummy", "text": "Tummy time, may bantay", "at": "c1"}, {"icon": "hold", "text": "Buhatin nang patayo", "at": "c1+2.2"}, {"icon": "seat", "text": "Bawas car seat, swing", "at": "c2"}], "note": "Mas epektibo before 4 months", "noteAt": "c3", "src": "AAP · NIH · NHS · Cleveland Clinic", "captions": ["Third: every week, ibahin ang direksyon niya sa crib, para iba ang nakadiin.", "Tummy time habang gising at may bantay, at buhatin siya nang patayo.", "Pagdating sa pupuntahan, ilabas na siya sa car seat. Bawasan din ang oras sa swing at bouncer.", "Mas epektibo 'to pag maaga, lalo na before four months, habang malambot pa ang bungo."]}
```

#### `tiltflag`: when to talk to the pedia: an amber bar with a pulsing speech bubble, rows with moving icons (head shape, tilt, can't turn, no change)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `label` | Up to 22, optional (default KAUSAPIN SI PEDIA). |
| `rows` | 1 to 4 `{"icon", "text", "at"}`: icon `shape`, `tilt`, `turn` or `same`, text up to 42. |
| `src` | Up to 34, optional. |

```json
{"id": "flags", "type": "tiltflag", "title": "Kailan *kakausapin?*", "label": "KAUSAPIN SI PEDIA", "rows": [{"icon": "shape", "text": "Nag-aalala sa hugis o laki ng ulo", "at": "c0+0.4"}, {"icon": "tilt", "text": "Laging nakatagilid ang ulo", "at": "c1"}, {"icon": "turn", "text": "Hirap lumingon", "at": "c1+1.6"}, {"icon": "same", "text": "Walang pagbabago kahit iniba ang posisyon", "at": "c2"}], "src": "NHS · Cleveland Clinic", "captions": ["Kausapin si pedia kung nag-aalala ka sa hugis o laki ng ulo niya,", "kung laging nakatagilid ang ulo niya o hirap siyang lumingon,", "o kung walang pagbabago kahit iniba n'yo na ang posisyon."]}
```

#### `quiltrefs`: the sources: a headline, a checked tag, a baby quilt whose patches fill as each numbered source slides in with a tick, a chip

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 5 `{"name", "sub", "at"}`: name up to 18, sub up to 20. |
| `chip` | Up to 28, optional, at `chipAt`. |

```json
{"id": "sources", "type": "quiltrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NIH", "sub": "Safe to Sleep", "at": "c1+0.6"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+1.2"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+1.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NIH, NHS, plus Cleveland Clinic as cross-check.", "Links nasa description."]}
```

#### `cuddlecard`: the closing teal card; a dad (man) holds the baby upright on his chest and sways while hearts float up

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "cuddlecard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- ep217 components -->
#### `sabinila`: the belief hook: a tag, the belief as a question, Lola rocking with a raised finger and a speech bubble (a dad holding a baby), two empty MYTH / FACT stamps that wobble

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters, optional. |
| `ask` | The belief as a question, up to 26, `*teal*` markup. |
| `optsAt` | When the two empty stamps pop in. |

```json
{"id": "hook", "type": "sabinila", "tag": "SABI NG MATATANDA", "ask": "Masasanay sa *karga?*", "optsAt": "c1", "captions": [{"say": "\"Huwag mong laging kargahin, masasanay 'yan!\"", "show": "\"Huwag mong laging kargahin, masasanay 'yan!\""}, "Narinig mo na ba 'to? Myth or fact?"]}
```

#### `downup`: why people say it: two panels, the baby put down in a crib cries, the same baby on a dad's (man) chest is calm, a note

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | Exactly 2 `{"text", "at"}` (put down, picked up), text up to 20. |
| `note` | Up to 30, optional, at `noteAt`. |

```json
{"id": "why", "type": "downup", "title": "Bakit *sinasabi?*", "rows": [{"text": "Ibinaba: iyak", "at": "c1"}, {"text": "Binuhat: tahimik", "at": "c2"}], "note": "Parang nasanay, 'di ba?", "noteAt": "c2+1", "captions": ["Gets ko kung bakit nila sinasabi.", "Pagbaba mo kay baby, iyak agad.", "Pagbuhat mo, tahimik."]}
```

#### `crymeter`: what the sources say: a crying baby next to an "iyak" meter that drains partway while the calm face takes over, rows with a source chip, an empty verdict box

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 3 `{"src", "text", "at"}`: src up to 8, text up to 36. |
| `dropAt` | When the meter drains. |
| `blank` | The empty verdict box, up to 20, optional, at `blankAt`. |

```json
{"id": "check", "type": "crymeter", "title": "Sabi ng *research*", "dropAt": "c1", "rows": [{"src": "AAP", "text": "First few months: respond agad", "at": "c0+0.8"}, {"src": "AAP", "text": "Mas kaunti ang iyak overall", "at": "c1"}, {"src": "NHS", "text": "Cuddles: secure, hindi clingy", "at": "c2"}], "blank": "Verdict: ?", "blankAt": "c3", "captions": ["Sabi ng AAP, sa first few months, respond agad sa iyak.", "Pag sinasagot mo ang iyak niya, mas kaunti ang iyak overall.", "Sabi naman ng NHS, cuddles won't make her clingy.", "Mas secure pa siya, kasi alam niyang nandiyan ka."]}
```

#### `bigverdict`: the verdict: MYTH and FACT take turns lighting up, then a full-size stamp slams with a burst, a label, a source line

| Field | Meaning |
| --- | --- |
| `ask` | Up to 26, `*teal*` markup. |
| `verdict` | `MYTH` (red) or `FACT` (green); slams at `stampAt`. |
| `label` | Up to 60, optional, at `labelAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "verdict", "type": "bigverdict", "ask": "Masasanay sa *karga?*", "verdict": "MYTH", "stampAt": "c1", "label": "You can't spoil a *young baby* sa yakap", "labelAt": "c2", "src": "AAP · NHS · MedlinePlus (NIH)", "captions": ["So, masasanay ba sa karga si baby?", "Myth!", "You can't spoil a young baby sa yakap at attention."]}
```

#### `cribbreak`: the safe break: the baby on her back in a bare crib while a dad (man) on a stool breathes in and out, ticked rows, a red warning

| Field | Meaning |
| --- | --- |
| `title` | Up to 28, optional. |
| `rows` | 1 to 3 `{"text", "at"}`, text up to 34. |
| `warn` | Red bar, up to 28, optional, at `warnAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "do", "type": "cribbreak", "title": "Pagod ka na? *Okay lang.*", "rows": [{"text": "Ilapag sa crib, nakatihaya", "at": "c2"}, {"text": "Walang unan, kumot o laruan", "at": "c2+2"}, {"text": "Breathe, balikan in 10-15 min", "at": "c3"}], "warn": "Never shake the baby", "warnAt": "c4", "src": "AAP", "captions": ["Kaya karga lang. Pero kung pagod ka na,", "at mukhang wala naman siyang sakit, okay lang magpahinga.", "Ilapag siya sa crib, nakatihaya, walang unan, kumot o laruan.", "Breathe ka muna, then balikan siya after about ten to fifteen minutes.", "At kahit pagod na pagod ka, never shake the baby. Humingi ng tulong."]}
```

#### `crytalk`: when to get help: two stacked groups, amber "kausapin si pedia" then red "emergency agad", rows with moving faces

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | Exactly 2 `{"label", "at", "rows"}`: label up to 22; 1 or 2 rows `{"icon", "text", "at"}`, icon `worry`, `cry`, `weak` or `odd`, text up to 34. |
| `src` | Up to 34, optional. |

```json
{"id": "flags", "type": "crytalk", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "at": "c0", "rows": [{"icon": "worry", "text": "Nag-aalala ka sa iyak niya", "at": "c0+0.6"}, {"icon": "cry", "text": "Hindi siya mapatahan", "at": "c0+2.6"}]}, {"label": "EMERGENCY AGAD", "at": "c1", "rows": [{"icon": "weak", "text": "Mahina o matinis ang iyak", "at": "c1+0.4"}, {"icon": "odd", "text": "Iba sa normal niyang iyak", "at": "c1+2"}]}], "src": "NHS · MedlinePlus (NIH)", "captions": ["Kausapin si pedia kung nag-aalala ka sa iyak niya, or hindi siya mapatahan.", "Pero kung mahina o matinis ang iyak, or iba sa normal niya, emergency agad."]}
```

#### `verdictrefs`: the sources: a headline, a checked tag, numbered cards, a magnifier with a tick that hops from card to card, a chip

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 3 `{"name", "sub", "at"}`: name up to 18, sub up to 20. |
| `chip` | Up to 28, optional, at `chipAt`. |

```json
{"id": "sources", "type": "verdictrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.7"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+1.4"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, and MedlinePlus.", "Links nasa description."]}
```

#### `lolahug`: the closing teal card; under it Lola hugs the baby and sways while hearts float up

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "lolahug", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": 0.4}, {"text": "Iba-iba ang bawat baby.", "at": 1.4}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": 2.2}], "captions": [{"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- ep220 components -->
#### `flakepov`: POV hook: a POV tag, the ask, a baby's head (bow) with yellow-white flakes that shimmer; a finger slides in toward them, then pulls back as a big stop hand pops up with a coral chip

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12, optional. |
| `ask` | Up to 24, `*teal*` markup. |
| `stop` | The stop chip, up to 28, optional; slams at `stopAt`. |
| `note` | Up to 30, optional; at `noteAt`. |

```json
{"id": "hook", "type": "flakepov", "tag": "POV", "ask": "Parang *balakubak?*", "stop": "Teka, huwag munang kutkutin", "stopAt": "c1+0.6", "captions": ["POV: may nakita kang parang balakubak sa ulo ni baby.", "Ang sarap kutkutin, 'di ba? Teka lang muna."]}
```

#### `towelhair`: the dad moment: after the bath a dad (man) holds the baby girl (bow) in a towel and rubs her hair, mom (a woman) leans in with a "?", a zoom circle shows flakes on her scalp, a name tag, mom's chip and the dad's chip

| Field | Meaning |
| --- | --- |
| `name` | The baby's name tag, up to 12. |
| `chip` | Mom's line, up to 32, at `chipAt`. |
| `stop` | The dad's chip, up to 28, at `stopAt`. |

```json
{"id": "kyra", "type": "towelhair", "name": "Kyra", "chip": "Misis: \"Dumi ba 'yan?\"", "chipAt": "c1", "stop": "Research muna", "stopAt": "c1+1.4", "captions": ["After maligo ni Kyra, may napansin akong dilaw na kaliskis sa anit niya.", "Tanong ni misis, dumi ba 'yan? Research muna."]}
```

#### `capnamed`: names it: a zoomed scalp circle with hair and greasy scales that shimmer (pop in at `scalesAt`), a name banner at `nameAt`, a big stat with a label at `statAt`, "not" chips that land with a red X drawn in, a note, a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `name` | Up to 16. |
| `stat` | Up to 5, optional; `statLabel` up to 26. |
| `nots` | 1 to 3 `{"text", "at"}`, up to 22. |
| `note` | Up to 30, optional; slams at `noteAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "what", "type": "capnamed", "title": "Ano *'yan?*", "name": "Cradle cap", "nameAt": "c0+0.5", "scalesAt": "c1", "stat": "7/10", "statLabel": "babies at 3 months", "statAt": "c2", "nots": [{"text": "Hindi dumi", "at": "c3"}, {"text": "Hindi allergy", "at": "c3+0.8"}, {"text": "Hindi nakakahawa", "at": "c3+1.6"}], "note": "Bihirang makati", "noteAt": "c4", "src": "AAP · NHS · Cleveland Clinic", "captions": ["First: cradle cap ang tawag diyan.", "Oily, scaly patches sa anit, puti o dilaw.", "Super common: mga seven in ten babies at three months, sabi ng AAP.", "Hindi ito dumi, hindi allergy, at hindi nakakahawa.", "Bihira din itong makati o masakit."]}
```

#### `softbrush`: care steps: numbered step cards drop in, each with a moving icon (oil drips, a soft brush strokes over flakes, shampoo bubbles rise), a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `steps` | 2 to 3 `{"icon", "text", "at"}`: icon `oil`, `brush` or `shampoo`, text up to 34. |
| `src` | Up to 40, optional. |

```json
{"id": "care", "type": "softbrush", "title": "Paano *alagaan?*", "steps": [{"icon": "oil", "text": "Makapal? Coconut o mineral oil", "at": "c1"}, {"icon": "brush", "text": "Soft baby brush, dahan-dahan", "at": "c3"}, {"icon": "shampoo", "text": "Mild baby shampoo, every other day", "at": "c4"}], "src": "AAP · NHS", "captions": ["Second: gentle na alaga.", "Makapal ang kaliskis?", "Palambutin muna sa kaunting coconut o mineral oil.", "Tapos dahan-dahang i-brush gamit ang soft baby brush.", "Then hugasan ng mild baby shampoo, mga every other day."]}
```

#### `nopickx`: what to avoid: a red IWASAN card; rows slide in and a red X draws over each icon (`pick`, `bottle`, `olive`), a note, a hair chip with a strand that regrows, a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `donts` | 1 to 3 `{"icon", "text", "at"}`, text up to 30. |
| `note` | Up to 34, optional; at `noteAt`. |
| `hair` | Up to 34, optional; at `hairAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "avoid", "type": "nopickx", "title": "Iwasan *'to*", "donts": [{"icon": "pick", "text": "Kutkutin o kamutin", "at": "c0+0.4"}, {"icon": "bottle", "text": "Adult o dandruff shampoo", "at": "c1"}, {"icon": "olive", "text": "Olive oil", "at": "c1+1.6"}], "note": "Medicated shampoo? Pedia muna", "noteAt": "c2", "hair": "May sumamang buhok? Tutubo ulit", "hairAt": "c3", "src": "AAP · NHS · Cleveland Clinic", "captions": ["Huwag kutkutin o kamutin, kasi pwedeng magka-infection.", "Iwas din sa adult o dandruff shampoo, at sa olive oil.", "Medicated shampoo? Tanungin muna si pedia.", "May sumamang konting buhok? Normal 'yan, tutubo ulit."]}
```

#### `hairgrow`: how long: three baby heads (bow) on a dashed path; at each beat a head pops, its hair grows and its flakes thin out, the last gets sparkles; labels, a note, a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `stages` | Exactly 3 `{"text", "at"}`, up to 18. |
| `note` | Up to 36, optional; slams at `noteAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "fade", "type": "hairgrow", "title": "Gaano *katagal?*", "stages": [{"text": "Weeks", "at": "c0+0.8"}, {"text": "Months", "at": "c0+1.8"}, {"text": "Bago mag-1 year", "at": "c1"}], "note": "Tuloy ang regular na shampoo", "noteAt": "c2", "src": "AAP · NHS · Cleveland Clinic", "captions": ["Third: kusa siyang nawawala, in weeks to months.", "Kadalasan, wala na bago mag-one year old.", "Kahit wala na, tuloy ang regular na shampoo para hindi bumalik."]}
```

#### `capflags`: when to get help: a towel-blue board with stitched edges, two or three tiers (teal `talk`, amber `now`, red `er`) with a coloured top edge, rows with small moving icons, a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | 2 to 3 `{"label", "tone", "at", "rows"}`: label up to 22, 1 to 3 rows `{"icon", "text", "at"}` (icon `slow`, `spread`, `ooze`, `swell`, `hurt`; text up to 36). |
| `src` | Up to 46, optional. |

```json
{"id": "flags", "type": "capflags", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "slow", "text": "Hindi gumaganda after a few weeks", "at": "c0+0.5"}, {"icon": "spread", "text": "Kumalat sa ibang parte ng katawan", "at": "c1"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c2", "rows": [{"icon": "ooze", "text": "May lumalabas na tubig, dugo o nana", "at": "c2+0.4"}, {"icon": "swell", "text": "Namamaga, sobrang pula o mainit", "at": "c3"}, {"icon": "hurt", "text": "Mabaho, o parang masakit kay baby", "at": "c4"}]}], "src": "AAP · NHS · Cleveland Clinic", "captions": ["Kausapin si pedia kung hindi gumaganda after a few weeks,", "o kung kumalat na sa ibang parte ng katawan.", "Pedia agad kung may lumalabas na tubig, dugo o nana,", "kung namamaga, sobrang pula o mainit,", "mabaho, o parang nasasaktan si baby."]}
```

#### `combrefs`: the sources: a headline, a "📚 MGA PINAGBATAYAN · checked" tag, cards with a comb-tooth number tab swing in while a little comb slides along each, a chip

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | The month the sources were checked, `MM/YYYY`. |
| `refs` | 1 to 4 `{"name", "sub", "at"}`: name up to 18, sub up to 20. |
| `chip` | Up to 28, optional; slams at `chipAt`. |

```json
{"id": "sources", "type": "combrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.6"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+1.2"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, at Cleveland Clinic.", "Links nasa description."]}
```

#### `brushcard`: the closing teal card; under it a dad (man) gently brushes the baby girl's (bow) hair with a soft brush while sparkles float up

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "brushcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```
<!-- /ep220 components -->

<!-- ep221 components -->
#### `andq`: the belief hook: a tag, the belief as a question, a baby girl (bow) in a wheeled walker rolling side to side while lola (a woman) cheers, two empty MYTH / FACT tags that bounce in

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters, optional. |
| `ask` | The belief as a question, up to 26, `*teal*` markup. |
| `optsAt` | When the two empty tags drop in. |

```json
{"id": "hook", "type": "andq", "tag": "SABI NG MATATANDA", "ask": "Andador para *maglakad?*", "optsAt": "c1", "captions": [{"say": "\"Mag-andador ka na, para mabilis maglakad!\"", "show": "\"Mag-andador ka na, para mabilis maglakad!\""}, "Narinig mo na ba 'to? Myth or fact?"]}
```

#### `walkwhy`: why people say it: two panels, the baby standing tall in a walker beside a ruler, the baby zooming across the floor with speed lines, a note

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | Exactly 2 `{"text", "at"}`, text up to 22. |
| `note` | Up to 32, optional, at `noteAt`. |

```json
{"id": "why", "type": "walkwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Nakatayo na si baby", "at": "c0+0.4"}, {"text": "Ang bilis gumalaw!", "at": "c1"}], "note": "Pero natututo ba talaga siya?", "noteAt": "c1+2", "captions": ["Gets ko why nila sinasabi.", "Nakatayo si baby, moving around the house, parang naglalakad na talaga."]}
```

#### `walkcheck`: what the sources say: a walker races over a 3 ft tape past a spinning stopwatch, rows with a source chip, an empty verdict box

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 3 `{"src", "text", "at"}`, text up to 30, src up to 12. |
| `blank` | Up to 20, optional, at `blankAt`. |

```json
{"id": "check", "type": "walkcheck", "title": "Sabi ng *research*", "rows": [{"src": "AAP", "text": "Hindi tumutulong maglakad", "at": "c0+0.5"}, {"src": "AAP", "text": "Pwede pang ma-delay", "at": "c1"}, {"src": "AAP", "text": "3+ feet in 1 second", "at": "c2"}], "blank": "Verdict: ?", "blankAt": "c2+1.8", "captions": ["Sabi ng AAP, hindi tumutulong ang walker para matutong maglakad.", "In fact, pwede pa nitong ma-delay ang paglakad niya.", "At ang bilis niya: more than three feet in one second!"]}
```

#### `walkhazard`: the dangers: four tiles (`stairs`, `hot`, `water`, `poison`) that flip in with moving icons, an amber warning, a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `tiles` | Exactly 4 `{"icon", "text", "at"}`, text up to 14. |
| `warn` | Up to 34, optional, at `warnAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "danger", "type": "walkhazard", "title": "Bakit *delikado?*", "tiles": [{"icon": "stairs", "text": "Hagdan", "at": "c0+0.3"}, {"icon": "hot", "text": "Paso", "at": "c0+1.6"}, {"icon": "water", "text": "Lunod", "at": "c1+0.2"}, {"icon": "poison", "text": "Lason", "at": "c1+1.6"}], "warn": "Kahit may bantay: hindi safe", "warnAt": "c3", "src": "AAP HealthyChildren.org", "captions": ["Pwede siyang mahulog sa hagdan, mapaso,", "malunod sa pool o bathtub, o makaabot ng lason.", "Sabi ng AAP, most walker injuries, nangyayari habang nakabantay ang adults.", "Kaya never safe ang walker, kahit katabi mo pa. Hindi ka aabot sa bilis niya."]}
```

#### `walkstamp`: the verdict: MYTH and FACT ride a wheeled cart that rolls left and right until `stampAt`, then the wheels pop off and a round stamp lands, a label and a source line

| Field | Meaning |
| --- | --- |
| `ask` | Up to 26, `*teal*` markup. |
| `verdict` | "MYTH" or "FACT". |
| `stampAt` | When the stamp lands. |
| `label` | Up to 60, optional, at `labelAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "verdict", "type": "walkstamp", "ask": "Andador para *maglakad?*", "verdict": "MYTH", "stampAt": "c1", "label": "Hindi tumutulong, *delikado pa*", "labelAt": "c2", "src": "AAP HealthyChildren.org", "captions": ["So, nakakatulong ba ang andador para mabilis maglakad?", "Myth!", "Hindi tumutulong, at delikado pa."]}
```

#### `walkswap`: what to do: the walker tips into a bin at `warnAt` with an amber note, then safer swaps (`center`, `playpen`, `chair`) with moving icons, a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `warn` | Up to 34, optional, at `warnAt`. |
| `rows` | 1 to 3 `{"icon", "text", "at"}`, text up to 32. |
| `src` | Up to 40, optional. |

```json
{"id": "do", "type": "walkswap", "title": "Ano ang *gagawin?*", "warn": "Walker? Itapon na, sabi ng AAP", "warnAt": "c0+0.3", "rows": [{"icon": "center", "text": "Activity center, walang gulong", "at": "c1"}, {"icon": "playpen", "text": "Playpen o play yard", "at": "c2"}, {"icon": "chair", "text": "High chair (mas malaki na)", "at": "c3"}], "src": "AAP · Cleveland Clinic", "captions": ["Ang payo ng AAP? Itapon na ang walker.", "Mas safe ang stationary activity center, kasi walang gulong,", "ang playpen o play yard,", "o high chair na may laruan sa tray, pag mas malaki na siya."]}
```

#### `walktier`: when to get help: two or three floor-board tiers (`talk`, `now`, `er`), rows with icons `worry`, `bump`, `sleepy`, `zap`, a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | 2 or 3 `{"label", "tone", "at", "rows"}`, label up to 22, 1 or 2 rows, text up to 34. |
| `src` | Up to 40, optional. |

```json
{"id": "flags", "type": "walktier", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "worry", "text": "Nag-aalala sa galaw o lakad", "at": "c0+0.4"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c2", "rows": [{"icon": "bump", "text": "Nauntog, wala pang 1 year", "at": "c2+0.4"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c3", "rows": [{"icon": "sleepy", "text": "Hirap gisingin", "at": "c4"}, {"icon": "zap", "text": "Nag-seizure", "at": "c4+1.2"}]}], "src": "CDC · AAP HealthyChildren.org", "captions": ["Nag-aalala ka sa galaw o lakad niya? Kausapin si pedia.", "Sabi ng CDC, huwag nang maghintay.", "Kung nauntog ang ulo at wala pang one year si baby, pedia agad.", "Pero kung pagkatapos mauntog,", "hirap gisingin o nag-seizure, emergency agad."]}
```

#### `wheelrefs`: the sources: a headline, a checked tag, cards that roll in with a turning wheel number badge, a chip

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | "MM/YYYY". |
| `refs` | 1 to 3 `{"name", "sub", "at"}`, name up to 18, sub up to 20. |
| `chip` | Up to 28, optional, at `chipAt`. |

```json
{"id": "sources", "type": "wheelrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "CDC", "sub": "cdc.gov", "at": "c1+0.6"}, {"name": "Cleveland Clinic", "sub": "clevelandclinic.org", "at": "c1+1.2"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, CDC, at Cleveland Clinic.", "Links nasa description."]}
```

#### `walkcard`: the closing teal card; under it a dad (man) on the floor holds the baby girl (bow) up on her feet while she bounces, hearts float up

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "walkcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": 0.4}, {"text": "Iba-iba ang bawat baby.", "at": 1.4}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": 2.2}], "captions": [{"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep221 components -->

<!-- ep222 components -->

#### `tintq`: the question hook: a tag, the ask, a swaddled baby girl (bow) whose face tints yellow under a pulsing sun-glow, a chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12, optional. |
| `ask` | Up to 24, `*amber*` markup. |
| `chip` | Up to 38, optional; `chipAt` beat. |

```json
{"id": "hook", "type": "tintq", "tag": "TANONG", "ask": "Dilaw si *baby?*", "chip": "Common sa mga newborn", "chipAt": 2.0, "captions": ["Dilaw ang mukha ni baby, few days after birth?", "Karamihan ng newborn, dumadaan diyan."]}
```

#### `lolawindow`: the dad moment: lola (a woman, gray bun) points at a sunny window while a dad (man) holds the baby girl (bow, a faint yellow face); a name tag, lola's chip, the dad's stop chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` | Up to 32, optional; `chipAt` beat. |
| `stop` | Up to 28, optional; `stopAt` beat. |

```json
{"id": "kyra", "type": "lolawindow", "name": "Kyra", "chip": "Lola: \"Paarawan mo!\"", "chipAt": 2.0, "stop": "Pedia muna, tapos research", "stopAt": 3.6, "captions": ["Day three ni Kyra, napansin kong medyo dilaw ang mukha niya.", "Sabi ni Lola, paarawan daw sa bintana.", "Tinawagan ko muna si pedia, tapos nag-research."]}
```

#### `bilidown`: names it: a name banner, a baby outline whose yellow tint slides down from the face to the legs as zone cards land, a day chip, a note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `name` | Up to 24; `nameAt` beat. |
| `day` | Up to 10, optional; `dayAt` beat. |
| `zones` | 2 to 4 `{"text", "at"}`, up to 10 each. |
| `note` | Up to 30, optional; `noteAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "what", "type": "bilidown", "title": "Ano *'yan?*", "name": "Jaundice · paninilaw", "nameAt": 0.8, "day": "Day 2–4", "dayAt": 3.6, "zones": [{"text": "Mukha", "at": 5.2}, {"text": "Chest", "at": 6.0}, {"text": "Tiyan", "at": 6.7}, {"text": "Legs", "at": 7.4}], "note": "Kadalasan mild at harmless", "noteAt": 6.8, "src": "AAP · NHS · MedlinePlus (NIH)", "captions": ["First: jaundice o paninilaw ang tawag diyan.", "Galing 'yan sa bilirubin na naiipon sa dugo ni baby.", "Kadalasan, napapansin at two to four days old.", "Nagsisimula sa mukha, tapos bumababa sa chest, tiyan at legs.", "Most babies, mild lang at harmless, sabi ng AAP."]}
```

#### `lightlook`: how to check: numbered cards with moving icons (`light` sun over a face, `eye` blinks, `press` a finger presses the nose), a note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `looks` | 2 to 3 `{"icon", "text", "at"}`, icon `light`, `eye` or `press`, text up to 38. |
| `note` | Up to 32, optional; `noteAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "check", "type": "lightlook", "title": "Paano *i-check?*", "looks": [{"icon": "light", "text": "Sa daylight o maliwanag na ilaw", "at": 1.6}, {"icon": "eye", "text": "Mata, ilalim ng dila, loob ng pisngi", "at": 2.0}, {"icon": "press", "text": "I-press nang gentle ang ilong o noo", "at": 5.2}], "note": "Dilaw? Sabihan agad si pedia", "noteAt": 6.8, "src": "AAP · NHS · MedlinePlus (NIH)", "captions": ["Second: paano i-check? Sa daylight o maliwanag na ilaw.", "Mas mahirap makita sa brown skin. Silipin ang puti ng mata,", "sa ilalim ng dila, at sa loob ng pisngi.", "Pwede ring i-press nang gentle ang dulo ng ilong o noo.", "Napansin mong dilaw? Sabihan agad si pedia para ma-check."]}
```

#### `sunnope`: sunlight? a sunny window beaming onto a bassinet; a red X draws over it, a source quote card, a note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `quote` | Up to 60; `quoteAt` beat; `xAt` draws the X. |
| `note` | Up to 34, optional; `noteAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "sun", "type": "sunnope", "title": "Paarawan *ba?*", "xAt": 2.0, "quote": "Sunlight: hindi safe na paraan para gamutin ang jaundice", "quoteAt": 2.4, "note": "Hindi bilad sa bintana ang sagot", "noteAt": 3.6, "src": "AAP HealthyChildren.org", "captions": ["Third: paarawan ba?", "Sabi ng AAP, hindi safe na paraan ang sunlight para gamutin ang jaundice.", "Kaya hindi bilad sa bintana ang sagot."]}
```

#### `feedclock`: what helps: a clock whose rim fills with twelve milk drops around a tilting bottle, a big count and label, a five-day calendar chip that ticks (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `count` | Up to 6. |
| `countLabel` | Up to 16, optional. |
| `chip` | Up to 28, optional; `chipAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "feed", "type": "feedclock", "title": "Ang *nakakatulong*", "count": "8–12", "countLabel": "dede a day", "chip": "First 5 days o mas maaga", "chipAt": 2.0, "src": "NHS · AAP · MedlinePlus (NIH)", "captions": ["Ang nakakatulong: dede nang madalas, mga eight to twelve times a day.", "At pa-check si baby kay pedia within her first five days,", "o mas maaga kung sabi ni pedia."]}
```

#### `tintflags`: when to get help: a sun-yellow board of two or three tiers (`talk`, `now`, `er`) with moving icons (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | 2 to 3 `{"label" (up to 22), "tone", "at", "rows"}`; rows 1 to 3 `{"icon", "text" (up to 38), "at"}`, icon `spread`, `diaper`, `calendar`, `newborn`, `sleepy` or `floppy`. |
| `src` | Up to 46, optional. |

```json
{"id": "flags", "type": "tintflags", "title": "Kailan *tatawag?*", "groups": [{"label": "PEDIA AGAD", "tone": "now", "at": 0.4, "rows": [{"icon": "spread", "text": "Dumidilaw pa, umaabot sa tiyan o legs", "at": 2.0}, {"icon": "diaper", "text": "Dark na ihi o maputlang pupu", "at": 3.6}, {"icon": "calendar", "text": "Lagpas two weeks, o lumalala", "at": 5.2}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": 6.8, "rows": [{"icon": "newborn", "text": "Dilaw sa first 24 hours", "at": 7.2}, {"icon": "sleepy", "text": "Mahirap gisingin, ayaw dumede, lagnat", "at": 8.4}, {"icon": "floppy", "text": "Lupaypay, naninigas, hirap huminga", "at": 10.0}]}], "src": "AAP · NHS · MedlinePlus (NIH)", "captions": ["Pedia agad kung lalong dumidilaw,", "o umaabot na sa tiyan, braso, legs o talampakan,", "kung dark ang ihi o maputla ang pupu,", "o hindi nawawala after two weeks, o lumalala.", "Emergency agad kung dilaw siya sa first twenty-four hours,", "o mahirap gisingin, ayaw dumede, o may lagnat,", "lupaypay, naninigas, o hirap huminga."]}
```

#### `lamprefs`: the sources: a headline, a checked tag, cards with a sun-glow number badge, a chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 4 `{"name" (up to 18), "sub" (up to 20), "at"}`. |
| `chip` | Up to 28, optional; `chipAt` beat. |

```json
{"id": "sources", "type": "lamprefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": 2.0}, {"name": "NHS", "sub": "nhs.uk", "at": 2.6}, {"name": "MedlinePlus", "sub": "NIH", "at": 3.2}], "chip": "📌 Links nasa description", "chipAt": 3.6, "captions": ["Hindi hula. Research 'to.", "AAP, NHS, at MedlinePlus ng NIH.", "Links nasa description."]}
```

#### `glowcard`: the closing teal card; under it a dad (man) bottle-feeds the baby girl (bow), hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "glowcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": 0.4}, {"text": "Iba-iba ang bawat baby.", "at": 2.0}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": 3.2}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep222 components -->

<!-- ep223 components -->

#### `tearq`: the question hook: a tag, the ask, a smiling, wide-awake swaddled baby girl (bow) with a tear rolling down one cheek and a little crust at the inner corner, a chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12, optional. |
| `ask` | Up to 26, `*amber*` markup. |
| `chip` | Up to 34, optional; `chipAt` beat. |

```json
{"id": "hook", "type": "tearq", "tag": "TANONG", "ask": "Luha kahit *'di umiiyak?*", "chip": "Common sa mga newborn", "chipAt": "c2", "captions": ["Laging teary ang eye ni baby, kahit hindi siya umiiyak?", "Tapos may muta pa pag-gising?", "Baka barado ang tear duct niya, pero si pedia ang magko-confirm."]}
```

#### `mutamorn`: the dad moment: a sunrise window, a dad (man) holding the baby girl (bow) with a teary eye, a "?" over him, a name tag, his chip, the stop chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` | Up to 30, optional; `chipAt` beat (the "?" pops then too). |
| `stop` | Up to 28, optional; `stopAt` beat. |

```json
{"id": "kyra", "type": "mutamorn", "name": "Kyra", "chip": "Pink eye ba 'to?", "chipAt": "c1", "stop": "Pedia muna, tapos research", "stopAt": "c2", "captions": ["Two weeks old pa lang si Kyra, laging watery ang isang eye niya.", "May muta pa pag-gising, kaya kinabahan ako: pink eye ba 'to?", "Pina-check ko kay pedia: blocked tear duct daw. Tapos nag-research ako."]}
```

#### `ductmap`: names it: a name banner, a whole smiling baby with a round close-up of her eye whose tear duct fills blue, a plug pops at its end and tears spill down the cheek, a stat chip, a note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `name` | Up to 24; `nameAt` beat. |
| `plugAt` | Beat for the plug (default 1.9 s); tears spill from 0.4 s later. |
| `stat` | Up to 28, optional; `statAt` beat. |
| `note` | Up to 34, optional; `noteAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "what", "type": "ductmap", "title": "Ano *'yan?*", "name": "Blocked tear duct", "nameAt": "c0+0.4", "plugAt": "c1", "stat": "About 1 sa 10 newborn", "statAt": "c1+0.4", "note": "Hindi pula ang mata", "noteAt": "c3", "src": "AAP · MedlinePlus (NIH)", "captions": ["First: may maliit na daluyan ang luha, from the eye papunta sa ilong.", "Sa about one in ten newborns, barado pa ito.", "Kaya umaapaw ang luha sa pisngi, at natutuyo bilang muta.", "Sa blocked tear duct lang, hindi pula ang mata at hindi namamaga ang eyelid."]}
```

#### `cottonsteps`: how to clean: numbered steps on a dashed path with moving icons (`hands` soap bubbles, `bowl` steam and a dipping cotton ball, `wipe` a cotton ball sweeping over a closed eye), a note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `steps` | 2 to 3 `{"icon", "text", "at"}`, icon `hands`, `bowl` or `wipe`, text up to 34. |
| `note` | Up to 32, optional; `noteAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "clean", "type": "cottonsteps", "title": "Paano *linisin?*", "steps": [{"icon": "hands", "text": "Hugas-kamay, bago at pagkatapos", "at": "c0+1.2"}, {"icon": "bowl", "text": "Bulak + maligamgam na tubig", "at": "c1"}, {"icon": "wipe", "text": "Bagong bulak bawat punas", "at": "c2"}], "note": "Kadalasan, walang gamot", "noteAt": "c3", "src": "AAP · NHS · Seattle Children's", "captions": ["Second: paano linisin? Hugas-kamay muna, bago at pagkatapos.", "Basain ang malinis na bulak sa maligamgam na tubig, tapos punasan ang muta.", "Fresh na cotton ball every wipe, tapos itapon.", "Kadalasan, walang gamot na kailangan, sabi ng AAP."]}
```

#### `swabmaybe`: massage? an "optional" badge, an eye with a cotton swab pressing gently at the inner corner, rule rows whose check marks draw in (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `badge` | Up to 20, optional; `badgeAt` beat. |
| `rules` | 1 to 3 `{"text", "at"}`, up to 34. |
| `src` | Up to 40, optional. |

```json
{"id": "massage", "type": "swabmaybe", "title": "Masahe *ba?*", "badge": "OPTIONAL · AAP", "badgeAt": "c0+1.2", "rules": [{"text": "Kung ituro lang ni pedia", "at": "c1"}, {"text": "Cotton swab, sobrang gentle", "at": "c1+1.2"}, {"text": "Hindi lalagpas sa once a day", "at": "c2"}], "src": "AAP · Seattle Children's", "captions": ["Third: masahe ba? Optional lang, sabi ng AAP. Bumubukas ito kahit walang masahe.", "Kung ituro ni pedia, cotton swab ang gamit, sobrang gentle,", "at hindi lalagpas sa once a day."]}
```

#### `ductyear`: how long: a twelve-month track filling segment by segment, a big number with a label, a smiling baby (bow), a chip, a teal note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `big` | Up to 5; `bigAt` beat. |
| `bigLabel` | Up to 20, optional. |
| `chip` | Up to 28, optional; `chipAt` beat. |
| `note` | Up to 40, optional; `noteAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "year", "type": "ductyear", "title": "Hanggang *kailan?*", "big": "90%+", "bigAt": "c0+0.6", "bigLabel": "kusang bumubukas", "chip": "Usually by 12 months", "chipAt": "c1", "note": "1 year na, basa pa? Kausapin si pedia", "noteAt": "c2", "src": "AAP · MedlinePlus (NIH)", "captions": ["Good news: more than ninety percent, kusang bumubukas,", "usually by twelve months old.", "Basa pa rin pagdating ng one year? Kausapin si pedia, baka i-refer sa eye doctor."]}
```

#### `eyetiers`: when to get help: an eye-chart blue board of two or three tiers (`talk`, `now`, `er`) with moving icons (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | 2 to 3 `{"label" (up to 22), "tone", "at", "rows"}`; rows 1 to 3 `{"icon", "text" (up to 38), "at"}`, icon `pus`, `lid`, `lump`, `month`, `cloudy`, `fever` or `sick`. |
| `src` | Up to 46, optional. |

```json
{"id": "flags", "type": "eyetiers", "title": "Kailan *tatawag?*", "groups": [{"label": "PEDIA AGAD", "tone": "now", "at": "c0", "rows": [{"icon": "pus", "text": "May nana o dikit ang talukap", "at": "c0+0.4"}, {"icon": "lid", "text": "Pula/maga ang eyelid, o may bukol", "at": "c1"}, {"icon": "month", "text": "Pula at malagkit, wala pang 1 month", "at": "c2"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c3", "rows": [{"icon": "lid", "text": "Sobrang pula/maga ang eyelid", "at": "c3+0.4"}, {"icon": "cloudy", "text": "Parang maulap ang gitna ng mata", "at": "c4"}, {"icon": "fever", "text": "Lagnat (under 12 weeks) o very sick", "at": "c4+1.4"}]}], "src": "AAP · NHS · Seattle Children's", "captions": ["Pedia agad, within the day, kung may nana o dikit ang talukap,", "pula o namamaga ang eyelid, o may pulang bukol sa sulok ng mata, malapit sa ilong,", "o pula at malagkit ang mata ng baby na wala pang one month.", "Emergency agad kung sobrang pula o sobrang maga ang eyelid,", "parang maulap ang gitna ng mata, o may lagnat ang baby na under twelve weeks,", "o mukhang sobrang may sakit siya."]}
```

#### `tissuerefs`: the sources: a headline, a checked tag, cards with a teardrop number badge, a chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 4 `{"name" (up to 18), "sub" (up to 20), "at"}`. |
| `chip` | Up to 28, optional; `chipAt` beat. |

```json
{"id": "sources", "type": "tissuerefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.5"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+1.0"}, {"name": "Seattle Children's", "sub": "cross-check", "at": "c1+1.5"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, MedlinePlus ng NIH, at Seattle Children's.", "Links nasa description."]}
```

#### `eyecard`: the closing teal card; under it a dad (man) dabs the baby girl's (bow) eye with a cotton ball, hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "eyecard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep223 components -->

<!-- ep224 components -->
#### `halikq`: the belief hook: a tag, the belief as a question; a Christmas room with a swinging parol, a mom (woman) holding the swaddled baby girl (bow), a tita (woman) and a tito (man) leaning in with puckered lips while kiss marks bob toward her; two empty gift-tag MYTH / FACT labels swing in (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22, optional. |
| `ask` | Up to 26, `*teal*` markup. |
| `optsAt` | Beat when the empty MYTH / FACT gift tags swing in. Never shows the verdict. |

```json
{"id": "hook", "type": "halikq", "tag": "SABI NG MATATANDA", "ask": "Bawal *halikan* si baby?", "optsAt": "c1", "captions": [{"say": "\"Huwag basta halikan si baby, baka mahawa!\"", "show": "\"Huwag basta halikan si baby, baka mahawa!\""}, "Ngayong Pasko, lahat gustong humalik kay baby. Myth or fact?"]}
```

#### `halikwhy`: why people say it: two panels, the baby girl in a ring of four visitors' faces that lean in by turns, and a tiny swaddled newborn asleep (breathing, a floating z) beside a big adult hand; a note (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | Exactly 2 `{"text" (up to 24), "at"}`: panel 1 the visitors, panel 2 the newborn. |
| `note` | Up to 30, optional; `noteAt` beat. |

```json
{"id": "why", "type": "halikwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Ang daming bisita", "at": "c1"}, {"text": "Ang liit pa niya", "at": "c2"}], "note": "Pero totoo ba?", "noteAt": "c2+1.2", "captions": ["Gets ko why sinasabi 'to ni Lola.", "Tuwing Pasko, ang daming bisita na gustong humalik.", "At ang liit pa ni baby, kaya parang ang dali niyang mahawa."]}
```

#### `halikcheck`: what the sources say: a whole sitting baby girl, dashed lines to a round inset of a tita's whole face with a small cold sore at the corner of her lips and drifting virus dots; labels outside with leader lines; rows with a source chip; an empty verdict box (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 4 `{"src" (up to 12), "text" (up to 30), "at"}`. |
| `blank` | Up to 20, optional; `blankAt` beat. |

```json
{"id": "check", "type": "halikcheck", "title": "Sabi ng *research*", "rows": [{"src": "NHS", "text": "Cold sore: naipapasa sa kiss", "at": "c0+1"}, {"src": "AAP", "text": "Delikado under 6 months", "at": "c2"}], "blank": "Verdict: ?", "blankAt": "c3+1.2", "captions": ["Sabi ng NHS, ang virus ng cold sore, herpes simplex,", "pwedeng maipasa kay baby kapag hinalikan siya ng may cold sore.", "Sabi ng AAP, delikado 'to sa babies under six months, lalo na sa newborns.", "Pinakadelikado daw sa first six weeks, sabi ng NHS."]}
```

#### `halikheal`: when a cold sore spreads: three round stage badges (whole faces: tingle, paltos, gumaling) on a dashed track; at `fillAt` a red NAKAKAHAWA bar fills across all three over 1.6 s; stage names, a label, a note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `steps` | Exactly 3 stage names, up to 10 each. `fillAt` beat. |
| `label` | Up to 34, `*teal*` markup; shows when the bar is full. |
| `note` | Up to 36, optional; `noteAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "heal", "type": "halikheal", "title": "Kailan *nakakahawa?*", "steps": ["Tingle", "Paltos", "Gumaling"], "fillAt": "c1", "label": "Mula tingle *hanggang gumaling*", "note": "Kakagaling lang? No kiss pa rin", "noteAt": "c3", "src": "NHS", "captions": ["Kailan nakakahawa ang cold sore?", "Sabi ng NHS, mula sa unang tingle, bago pa lumabas ang paltos,", "hanggang tuluyang gumaling ang sore.", "At kung nagka-cold sore ka recently, huwag pa ring halikan si baby."]}
```

#### `halikstamp`: the verdict: two Christmas gift boxes, MYTH and FACT, shake in turn every 0.5 s until `stampAt`, then both lids pop off with confetti and a round stamp lands; a label and a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 26. |
| `verdict` | `MYTH` or `FACT`; `stampAt` beat. |
| `label` | Up to 60, optional; `labelAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "verdict", "type": "halikstamp", "ask": "Bawal nga bang *humalik?*", "verdict": "FACT", "stampAt": "c1", "label": "Lalo na kung *may cold sore*", "labelAt": "c2", "src": "NHS · AAP", "captions": ["So, totoo bang huwag basta halikan si baby?", "Fact!", "Lalo na kung may cold sore ka, o kakagaling lang."]}
```

#### `halikdo`: what to do: a dad (man) holds the swaddled baby girl while a tita (woman) a step away (a dashed line) blows a flying kiss whose heart floats over and stops short of her; rows with moving icons (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `rows` | 1 to 3 `{"icon", "text" (up to 32), "at"}`, icon `nokiss` (crossed-out lips), `hands` (hands with soap bubbles) or `cover` (a face with a little patch over a lip sore, a fingertip that stops short). |
| `src` | Up to 40, optional. |

```json
{"id": "do", "type": "halikdo", "title": "Ano ang *gagawin?*", "rows": [{"icon": "nokiss", "text": "Cold sore? Walang kiss muna", "at": "c0+0.8"}, {"icon": "hands", "text": "Hugas kamay bago kargahin", "at": "c1"}, {"icon": "cover", "text": "Takpan ang sore, huwag hawakan", "at": "c2"}], "src": "NHS", "captions": ["Ano'ng gagawin? May cold sore? Walang kiss muna kay baby.", "Lahat, maghugas ng kamay bago kargahin si baby, sabi ng NHS.", "Takpan ang cold sore, at huwag itong hawakan."]}
```

#### `haliktier`: when to get help: one to three tier cards with a coloured top band and a little bow (`talk` teal, `now` amber, `er` red) and round icon badges (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | 1 to 3 `{"label" (up to 24), "tone", "at", "rows"}`; rows 1 to 3 `{"icon", "text" (up to 34), "at"}`, icon `blister` (small blisters on skin), `bottle` (a bottle pushed away), `sleepy` (a sleepy baby face) or `lungs` (a pale-blue baby face with breath lines). |
| `src` | Up to 40, optional. |

```json
{"id": "flags", "type": "haliktier", "title": "Kailan *magpapatingin?*", "groups": [{"label": "PEDIA AGAD", "tone": "now", "at": "c0", "rows": [{"icon": "blister", "text": "Paltos o sores: balat, mata, bibig", "at": "c0+0.3"}, {"icon": "bottle", "text": "Lagnat, mahina dumede, iritable", "at": "c1"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c4", "rows": [{"icon": "sleepy", "text": "Lupaypay o mahirap gisingin", "at": "c4+0.3"}, {"icon": "lungs", "text": "Hirap huminga o nangangasul", "at": "c5"}]}], "src": "NHS · AAP", "captions": ["May paltos o sores sa balat, mata, o bibig?", "May lagnat, mahina dumede, o iritable at ayaw kumalma? Pedia agad.", "Madalas walang paltos, sabi ng NHS,", "kaya bantayan ang buong itsura niya.", "Lupaypay, mahirap gisingin, nag-seizure, o iyak nang iyak na hindi mapatahan?", "Hirap huminga, o nangangasul ang dila o balat? Emergency agad."]}
```

#### `halikrefs`: the sources: a headline, a checked tag, a string of twinkling Christmas lights, cards that drop in at their beats with a round ornament number badge (red and green in turn), a chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | Month the sources were checked, `MM/YYYY`. |
| `refs` | 1 to 4 `{"name" (up to 18), "sub" (up to 22, optional), "at"}`. |
| `chip` | Up to 28, optional; `chipAt` beat. |

```json
{"id": "sources", "type": "halikrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "Cold sores, herpes", "at": "c1+0.6"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP at NHS.", "Links nasa description."]}
```

#### `halikcard`: the closing teal card; under it a swinging parol, a mom (woman) holding the swaddled baby girl (bow) and a dad (man) sway; hearts and stars float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text" (up to 52), "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "halikcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `wikaq`: the belief hook: a tag, the belief as a question; a dad (man) and a mom (woman) either side of the baby girl (bow) in a bouncer, an English and a Tagalog speech bubble pop in turn while she looks from one to the other; two empty speech-bubble MYTH / FACT tags (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22, optional. |
| `ask` | Up to 24, `*teal*` markup. |
| `optsAt` | Beat when the empty MYTH / FACT tags drop in. Never shows the verdict. |

```json
{"id": "hook", "type": "wikaq", "tag": "SABI NG MATATANDA", "ask": "Dalawang *language?*", "optsAt": "c1", "captions": [{"say": "\"Isang language lang muna kay baby, baka malito at matagalang magsalita!\"", "show": "\"Isang language lang muna kay baby, baka malito at matagalang magsalita!\""}, "Narinig mo na ba 'to? Myth or fact?"]}
```

#### `wikawhy`: why people say it: two panels, the whole baby girl with two tangled word bubbles (milk / dede) and a spinning question mark, lola (a woman) with a sweat drop and a flipping hourglass; a note (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | Exactly 2 `{"text" (up to 24), "at"}`: panel 1 the baby, panel 2 lola. |
| `note` | Up to 30, optional; `noteAt` beat. |

```json
{"id": "why", "type": "wikawhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Mix-mix ang words", "at": "c1"}, {"text": "Baka ma-late magsalita?", "at": "c2"}], "note": "Pero totoo ba?", "noteAt": "c2+1.2", "captions": ["Gets ko why nila sinasabi.", "Pag dalawa ang language sa bahay, minsan mix-mix ang words ni toddler.", "Mukhang nalilito siya, kaya nakakakaba."]}
```

#### `wikacheck`: what the sources say: a whole sitting baby girl, dashed lines to a round inset of one word jar with blue (English) and yellow (Tagalog) word chips that bob; labels outside with leader lines; rows with a source chip; an empty verdict box (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 4 `{"src" (up to 12), "text" (up to 30), "at"}`. |
| `blank` | Up to 20, optional; `blankAt` beat. |

```json
{"id": "check", "type": "wikacheck", "title": "Sabi ng *research*", "rows": [{"src": "AAP", "text": "Hindi cause ng speech delay", "at": "c0+1"}, {"src": "AAP", "text": "Mix-mix na words: normal", "at": "c1"}, {"src": "AAP", "text": "Same milestones", "at": "c3"}], "blank": "Verdict: ?", "blankAt": "c4+1.2", "captions": ["Sabi ng AAP, speech or language problems are not caused by learning multiple languages.", "Normal din na mix ang words niya sa isang sentence.", "Usually by age three, napaghihiwalay na niya ang dalawa.", "Same milestones din: first word around twelve months,", "at two-word phrases by twenty-four months."]}
```

#### `wikawords`: words add up: three jars (language 1 + language 2 = total) fill at `countAt` while their numbers count up over 1.2 s; language labels; a label, a note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `pair` | Exactly 2 `{"lang" (up to 10), "n" (whole number 1 to 999)}`; the third jar shows their sum. `countAt` beat. |
| `label` | Up to 34, `*teal*` markup. |
| `note` | Up to 36, optional; `noteAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "words", "type": "wikawords", "title": "Paano ang *words?*", "pair": [{"lang": "English", "n": 25}, {"lang": "Tagalog", "n": 25}], "countAt": "c1", "label": "Total: *about the same*", "note": "Halimbawa lang ito ng AAP", "noteAt": "c2+1", "src": "AAP HealthyChildren.org", "captions": ["E paano ang vocabulary? Halimbawa ng AAP:", "twenty-five words sa English, twenty-five sa Tagalog.", "Ang total, about the same as a kid learning one language."]}
```

#### `wikastamp`: the verdict: two big speech bubbles, MYTH and FACT, bob in turn every 0.5 s until `stampAt`, then both pop with burst lines and a round stamp lands; a label and a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 26. |
| `verdict` | `MYTH` or `FACT`; `stampAt` beat. |
| `label` | Up to 60, optional; `labelAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "verdict", "type": "wikastamp", "ask": "Malilito ba si *baby?*", "verdict": "MYTH", "stampAt": "c1", "label": "Hindi nakakalito, *hindi cause ng speech delay*", "labelAt": "c2", "src": "AAP HealthyChildren.org", "captions": ["So, malilito ba si baby sa dalawang language?", "Myth!", "Hindi siya malilito, and it won't cause a speech delay."]}
```

#### `wikatalk`: what to do: a dad (man) reads a picture book to the baby girl (bow) on his lap, a page flips and music notes float up; rows with moving icons (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `rows` | 1 to 3 `{"icon", "text" (up to 32), "at"}`, icon `talk` (two speech bubbles), `bath` (a baby in a little tub with bubbles) or `sing` (music notes). |
| `src` | Up to 40, optional. |

```json
{"id": "do", "type": "wikatalk", "title": "Ano ang *gagawin?*", "rows": [{"icon": "talk", "text": "Language na komportable ka", "at": "c0+0.8"}, {"icon": "bath", "text": "Kwentuhan habang nag-aalaga", "at": "c1"}, {"icon": "sing", "text": "Kanta, libro, ulitin sounds niya", "at": "c2"}], "src": "AAP · NHS", "captions": ["Ano'ng gagawin? Use the language na pinaka-komportable ka, sabi ng AAP at NHS.", "Kwentuhan siya habang nagpapadede, nagpapalit, o nagpapaligo.", "Kantahan, basahan ng libro, at ulitin ang sounds na ginagawa niya."]}
```

#### `wikatier`: when to get help: one to three speech-bubble tier cards with a coloured top band (`talk` teal, `now` amber, `er` red) and round icon badges (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | 1 to 3 `{"label" (up to 24), "tone", "at", "rows"}`; rows 1 to 3 `{"icon", "text" (up to 34), "at"}`, icon `cal18`, `cal2y`, `lost` (a fading word bubble) or `worry` (a parent with a question mark). |
| `src` | Up to 40, optional. |

```json
{"id": "flags", "type": "wikatier", "title": "Kailan *kakausapin?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "cal18", "text": "Wala pang 3 words", "at": "c0+0.3"}, {"icon": "cal2y", "text": "Wala pang 2 words together", "at": "c1"}]}, {"label": "HUWAG MAGHINTAY", "tone": "now", "at": "c2", "rows": [{"icon": "lost", "text": "May nawalang words o skills", "at": "c2+0.3"}, {"icon": "worry", "text": "Worried ka? Sabihin agad", "at": "c3"}]}], "src": "CDC · AAP", "captions": ["By eighteen months, hindi pa sumusubok ng three words, bukod sa mama o dada?", "By two years, wala pang two words together? Kausapin si pedia.", "May nawalang words o skills na alam na niya?", "O worried ka lang? Don't wait, sabi ng CDC.", "Kung may speech problem, lalabas 'yan sa lahat ng language niya, sabi ng AAP."]}
```

#### `wikarefs`: the sources: a headline, a checked tag, cards that slide in from alternating sides with a speech-bubble number badge (blue and yellow in turn), a chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | Month the sources were checked, `MM/YYYY`. |
| `refs` | 1 to 4 `{"name" (up to 18), "sub" (up to 22, optional), "at"}`. |
| `chip` | Up to 28, optional; `chipAt` beat. |

```json
{"id": "sources", "type": "wikarefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "Learning to talk", "at": "c1+0.5"}, {"name": "CDC", "sub": "Milestones", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, at CDC.", "Links nasa description."]}
```

#### `wikacard`: the closing teal card; under it a mom (woman) holds the baby girl (bow) while a dad (man) leans in, both sway; hearts and letter bubbles float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text" (up to 52), "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "wikacard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `bigkisq`: the belief hook: a tag, the belief as a question, a smiling baby girl (bow) lying on a mat while lola (a woman) wraps a striped bigkis round her tummy, its loose end flutters; two empty MYTH / FACT tags (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22, optional. |
| `ask` | Up to 26, `*teal*` markup. |
| `optsAt` | Beat when the empty MYTH / FACT tags drop in. Never shows the verdict. |

```json
{"id": "hook", "type": "bigkisq", "tag": "SABI NG MATATANDA", "ask": "Bigkis para sa *pusod?*", "optsAt": "c1", "captions": [{"say": "\"Lagyan mo ng bigkis si baby, para hindi lumuwa ang pusod!\"", "show": "\"Lagyan mo ng bigkis si baby, para hindi lumuwa ang pusod!\""}, "Narinig mo na ba 'to? Myth or fact?"]}
```

#### `pusodwhy`: why people say it: two panels, the whole baby girl crying with her belly-button bump swelling and settling, a worried dad (man) with a thumping heart; a note (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | Exactly 2 `{"text" (up to 22), "at"}`: panel 1 the crying baby, panel 2 the dad. |
| `note` | Up to 32, optional; `noteAt` beat. |

```json
{"id": "why", "type": "pusodwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Umuumbok pag umiiyak", "at": "c1"}, {"text": "Nakakakaba!", "at": "c1+1.8"}], "note": "Pero kailangan ba ng bigkis?", "noteAt": "c1+3.2", "captions": ["Gets ko why nila sinasabi.", "Minsan, umuumbok ang pusod ni baby, lalo na pag umiiyak. Nakakakaba talaga."]}
```

#### `holecheck`: what the sources say: a whole sitting baby girl with a ring on her belly button and a round close-up beside her (skin over two muscle bands with a small gap, a bump pushing through and back); labels outside with leader lines; rows with a source chip; an empty verdict box (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 4 `{"src" (up to 12), "text" (up to 30), "at"}`. |
| `blank` | Up to 20, optional; `blankAt` beat. |

```json
{"id": "check", "type": "holecheck", "title": "Sabi ng *research*", "rows": [{"src": "AAP", "text": "1 in 5 newborns", "at": "c0+1"}, {"src": "MedlinePlus", "text": "Kadalasan, hindi masakit", "at": "c1"}, {"src": "AAP", "text": "Binder: hindi gumagana", "at": "c2"}, {"src": "MedlinePlus", "text": "Tape: hindi rin nawawala", "at": "c3"}], "blank": "Verdict: ?", "blankAt": "c3+1.6", "captions": ["Sabi ng AAP, about one in five newborns, may maliit na butas sa muscle sa ilalim ng pusod.", "'Yan ang umbilical hernia. Kadalasan, hindi 'yan masakit.", "Pero ang bigkis? Sabi ng AAP, binders don't work, at pwede pang lumala o mairita ang skin.", "Sabi naman ng MedlinePlus, hindi rin ito mawawala sa tape o strapping."]}
```

#### `closeyears`: it closes on its own: a 0-4 year track; at `countAt` a little baby walks it while gap rings pop in above each year, each smaller, and a big percent counts up; a label, a note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `pct` | Whole number 1 to 100, shown as `~N%`; `countAt` beat (counts over 1.2 s). |
| `label` | Up to 30, `*teal*` markup. |
| `note` | Up to 34, optional; `noteAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "close", "type": "closeyears", "title": "Kusang *sumasara*", "pct": 90, "countAt": "c1", "label": "sarado na by *4 years old*", "note": "Kadalasan, walang treatment", "noteAt": "c1+3", "src": "AAP · MedlinePlus", "captions": ["Ang good news? Kusa itong sumasara, kahit walang ginagawa.", "Sabi ng AAP, about ninety percent, sarado na pagdating ng four years old."]}
```

#### `bandstamp`: the verdict: MYTH and FACT tags hang from a striped cloth band and swing in turn until `stampAt`, then the band snaps, the tags fall and a round stamp lands; a label and a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 26. |
| `verdict` | `MYTH` or `FACT`; `stampAt` beat. |
| `label` | Up to 60, optional; `labelAt` beat. |
| `src` | Up to 40, optional. |

```json
{"id": "verdict", "type": "bandstamp", "ask": "Bigkis para sa *pusod?*", "verdict": "MYTH", "stampAt": "c1", "label": "Hindi tumutulong, *pwede pang makasama*", "labelAt": "c2", "src": "AAP HealthyChildren.org", "captions": ["So, kailangan ba ng bigkis para hindi lumuwa ang pusod?", "Myth!", "Hindi tumutulong, at pwede pang makasama."]}
```

#### `letbe`: what to do: a calm baby girl asleep on a mat, her tummy rising slowly; rows with moving icons (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `rows` | 1 to 3 `{"icon", "text" (up to 32), "at"}`, icon `cry` (a bump that grows and settles), `nopush` (a hand, crossed out) or `noband` (a striped band, crossed out). |
| `src` | Up to 40, optional. |

```json
{"id": "do", "type": "letbe", "title": "Ano ang *gagawin?*", "rows": [{"icon": "cry", "text": "Normal: lumalaki pag umiiyak", "at": "c0+0.8"}, {"icon": "nopush", "text": "Huwag itulak pabalik", "at": "c1"}, {"icon": "noband", "text": "Walang bigkis, walang tape", "at": "c2"}], "src": "AAP · NIH · Cleveland Clinic", "captions": ["Ano'ng gagawin? Normal na lumalaki ang umbok pag umiiyak, at lumiliit pag relaxed siya.", "Huwag mong itulak pabalik, sabi ng Cleveland Clinic.", "At wala nang bigkis o tape."]}
```

#### `bulgetier`: when to get help: two or three tier cards with a coloured spine (`talk` teal, `now` amber, `er` red) and round icon badges (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | 2 to 3 `{"label" (up to 22), "tone", "at", "rows"}`; rows 1 to 3 `{"icon", "text" (up to 34), "at"}`, icon `calendar`, `worry`, `hard` or `vomit`. |
| `src` | Up to 40, optional. |

```json
{"id": "flags", "type": "bulgetier", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "calendar", "text": "May umbok pa sa 3 to 4 years", "at": "c0+0.5"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c1", "rows": [{"icon": "hard", "text": "Matigas, masakit o namumula", "at": "c1+0.4"}, {"icon": "vomit", "text": "Kasabay: sumusuka, ayaw dumede", "at": "c2"}]}], "src": "AAP · MedlinePlus · Seattle Children's", "captions": ["May umbok pa rin pagdating ng three to four years old? Kausapin si pedia.", "Pero kung ang umbok ay matigas, masakit, o namumula,", "o kasabay nito, sumusuka siya o ayaw dumede, emergency agad."]}
```

#### `sashrefs`: the sources: a headline, a checked tag, a striped ribbon down the left with cards hanging from it on knot number badges, a chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 4 `{"name" (up to 18), "sub" (up to 20), "at"}`. |
| `chip` | Up to 28, optional; `chipAt` beat. |

```json
{"id": "sources", "type": "sashrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+0.5"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+1.0"}, {"name": "Seattle Children's", "sub": "cross-check", "at": "c1+1.5"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, MedlinePlus ng NIH, Cleveland Clinic, at Seattle Children's.", "Links nasa description."]}
```

#### `pusodcard`: the closing teal card; under it a dad (man) holds the baby girl (bow) up nose-to-nose, both sway, hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "pusodcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep224 components -->

<!-- ep225 components -->
#### `kukoq`: the question hook: a tag, the ask, a smiling swaddled baby girl (bow) with a little pink scratch on her cheek, one tiny hand waving by her face, a chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12. |
| `ask` | Up to 24, `*teal*` markup. |
| `chip` / `chipAt` | Up to 34; when it slams. |

```json
{"id": "hook", "type": "kukoq", "tag": "TANONG", "ask": "Gasgas sa *mukha?*", "chip": "Nangyayari sa newborn", "chipAt": "c1", "captions": ["May gasgas sa mukha si baby, galing sa sarili niyang kuko?", "Nangyayari 'yan sa newborn. Pero paano gupitin ang ganito kaliit na kuko?"]}
```

#### `kukonap`: the dad moment: the baby girl (bow) on a play mat waving her hands, a dad (man) kneeling with a tiny nail clipper that shakes, sweat drops, a name tag, his chip, the stop chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 30. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "kukonap", "name": "Kyra", "chip": "Ang liit ng daliri niya!", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": ["Three weeks old si Kyra, may maliit na gasgas sa pisngi niya.", "Hawak ko na ang nail clipper, pero kinakabahan ako.", "Kaya nag-research muna ako."]}
```

#### `wavehand`: why: a name banner, a whole smiling baby girl (bow) whose arms wave, a round close-up of her tiny hand whose nail grows, labels outside with leader lines, a stat chip, a note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `name` / `nameAt` | Up to 24. |
| `stat` / `statAt` | Up to 30. |
| `note` / `noteAt` | Up to 34. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "wavehand", "title": "Bakit *nagagasgas?*", "name": "Wala pang control", "nameAt": "c0+0.6", "stat": "Mabilis humaba ang kuko", "statAt": "c1", "note": "Kaya i-trim nang regular", "noteAt": "c3", "src": "MedlinePlus (NIH) · NHS", "captions": ["Bakit? Wala pang control si baby sa galaw ng kamay niya.", "Malambot ang kuko niya, pero mabilis humaba,", "at kapag mahaba o matulis na, nakakagasgas pa rin.", "Kaya kailangan itong i-trim nang regular."]}
```

#### `trimtools`: which tool: tool cards with moving icons (`file` an emery board sweeps, `clip` a baby clipper clicks, `snip` round-tip scissors snip) and an optional tag, a dashed red card with an adult clipper crossed out, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `tools` | 2 to 3 `{"icon", "text", "tag"?, "at"}`; text up to 30, tag up to 14. |
| `nope` / `nopeAt` | Up to 28; the red X draws 0.25 s later. |
| `src` | Up to 40. |

```json
{"id": "tools", "type": "trimtools", "title": "Anong *gamit?*", "tools": [{"icon": "file", "text": "Nail file o emery board", "tag": "PINAKA-SAFE", "at": "c0+1.0"}, {"icon": "clip", "text": "Baby nail clipper", "at": "c1"}, {"icon": "snip", "text": "Baby scissors, bilog ang dulo", "at": "c1+1.2"}], "nope": "Pang-adult na clipper", "nopeAt": "c2", "src": "MedlinePlus (NIH) · NHS · AAP", "captions": ["Anong gamit? Pinaka-safe ang nail file o emery board, sabi ng NIH.", "Pwede rin ang baby nail clipper, o baby scissors na bilog ang dulo.", "Pero huwag ang pang-adult na nail clipper."]}
```

#### `naptrim`: when: a night window with a glowing moon and twinkling stars over a baby girl (bow) asleep in a crib, z's floating up, option cards with moving icons (`moon`, `bath`), a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `opts` | 1 to 3 `{"icon", "text", "at"}`; text up to 28. |
| `src` | Up to 40. |

```json
{"id": "when", "type": "naptrim", "title": "*Kailan?*", "opts": [{"icon": "moon", "text": "Habang tulog o relaxed", "at": "c0+0.8"}, {"icon": "bath", "text": "After bath, kung kalmado", "at": "c2"}], "src": "AAP · NHS · MedlinePlus (NIH)", "captions": ["Kailan? Habang tulog o relaxed siya,", "para hindi masyadong gumagalaw ang kamay.", "Pwede rin after bath, kung kalmado siya."]}
```

#### `tippress`: how: a small sleeping baby girl (bow) with a ring on her hand and a round close-up of her fingertip where a thumb presses the skin down and away from the nail while an emery board sweeps, rule rows with a drawn check (or a red X for `"no": true`), a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rules` | 1 to 3 `{"text", "no"?, "at"}`; text up to 36. |
| `src` | Up to 40. |

```json
{"id": "how", "type": "tippress", "title": "*Paano?*", "rules": [{"text": "I-press pababa ang balat ng daliri", "at": "c0+1.0"}, {"text": "Huwag kagatin ang kuko", "no": true, "at": "c2"}], "src": "AAP", "captions": ["Paano? I-press pababa ang balat ng daliri,", "palayo sa kuko, para hindi masugatan.", "At huwag kagatin ang kuko ni baby. Pwedeng magka-skin infection, sabi ng AAP."]}
```

#### `nailcal`: how often: rows with a hand or foot icon, a label, a strip of days (a week: 7, a month: 30) where `count` trim days tick pink, a text; a teal note, a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rows` | 1 to 2 `{"icon": hand/foot, "label", "per": week/month, "count": 1-3, "text", "at"}`; label up to 14, text up to 24. |
| `note` / `noteAt` | Up to 52. |
| `src` | Up to 40. |

```json
{"id": "often", "type": "nailcal", "title": "Gaano *kadalas?*", "rows": [{"icon": "hand", "label": "Fingernails", "per": "week", "count": 2, "text": "1 o 2 beses a week", "at": "c0+1.0"}, {"icon": "foot", "label": "Toenails", "per": "month", "count": 2, "text": "1 o 2 beses a month", "at": "c2"}], "note": "Mukhang ingrown? Okay lang kung walang pula o nana", "noteAt": "c3", "src": "AAP · MedlinePlus (NIH)", "captions": ["Gaano kadalas? Sa fingernails, at least once a week,", "minsan twice pa sa first weeks, kasi mabilis humaba.", "Sa toenails, once or twice a month lang.", "Mukhang ingrown ang toenail niya? Kadalasan, okay lang 'yan,", "basta walang pamumula o nana, sabi ng AAP."]}
```

#### `nailtiers`: when to get help: a nail-pink board of one to three tiers (`talk`, `now`, `er`) with moving fingertip icons (`red`, `hard`, `pus`, `worry`) (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1 to 3 `{"label", "tone", "at", "rows"}`; label up to 22; 1 to 3 rows `{"icon", "text", "at"}`, text up to 40. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "nailtiers", "title": "Kailan *tatawag?*", "groups": [{"label": "PEDIA AGAD", "tone": "now", "at": "c0", "rows": [{"icon": "red", "text": "Pula o maga ang balat sa gilid ng kuko", "at": "c0+0.5"}, {"icon": "hard", "text": "Tumitigas ang balat sa gilid ng kuko", "at": "c1"}, {"icon": "pus", "text": "May nana", "at": "c2"}]}], "src": "AAP", "captions": ["Pedia agad kung pula o namamaga ang balat sa gilid ng kuko,", "kung tumitigas ito,", "o kung may nana."]}
```

#### `clipperrefs`: the sources: a headline, a checked tag, cards with a fingernail-shaped number badge, a chip (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 4 `{"name", "sub"?, "at"}`; name up to 18, sub up to 20. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "clipperrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+0.5"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, MedlinePlus ng NIH, at NHS.", "Links nasa description."]}
```

#### `kukocard`: the closing teal card; under it a dad (man) holds the sleeping baby girl (bow) and gently files her tiny nails, hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "kukocard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep225 components -->

<!-- ep229 components -->
#### `paligoq`: guess-the-number hook: a tag, the ask, three tub tiles with a count each drop in (0.5, 0.8, 1.1 s) and bob; at okAt the tile at `pick` glows teal with a check and the others fade grey; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12. |
| `ask` | Up to 24, `*teal*` markup. |
| `tiles` | Exactly 3 counts, up to 4 characters each ("3x"). |
| `pick` / `okAt` | Index (0-2) of the right tile; when it lights up. |
| `chip` / `chipAt` | Up to 30; when it slams. |

```json
{"id": "hook", "type": "paligoq", "tag": "PALIGO", "ask": "Ilang *paligo* a week?", "tiles": ["7x", "14x", "3x"], "pick": 2, "okAt": "c1", "chip": "Hindi kailangan araw-araw", "chipAt": "c1+0.6", "captions": ["Araw-araw ba dapat paliguan si baby?", "Sa first year niya, hindi kailangan araw-araw."]}
```

#### `pawisdad`: the dad moment: a hot afternoon, a sun in the window, a stand fan whose blades spin, a dad (man) holding the sweaty baby girl (bow), sweat drops fall; a thought bubble with a little tub and "2x?" and his chip at chipAt; a name tag; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "pawisdad", "name": "Kyra", "chip": "Paliguan ko ulit?", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": [{"say": "Two PM, ang init, pawis na pawis si Kyra.", "show": "Two p.m., ang init, pawis na pawis si Kyra."}, "Naligo na siya kaninang umaga, pero paliguan ko kaya ulit?", "Kaya nag-research muna ako."]}
```

#### `tubweek`: how often: a seven-day strip where `count` little tubs pop onto every other day from countAt (0.35 s apart), then a big count and its label; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `count` / `countAt` | 1-4 tubs; when they start. |
| `label` | Up to 26. |
| `note` / `noteAt` | Up to 32. |
| `src` | Up to 40. |

```json
{"id": "often", "type": "tubweek", "title": "Gaano *kadalas?*", "count": 3, "countAt": "c0+0.4", "label": "a week, sa first year", "note": "Madalas? Pwedeng matuyo ang skin", "noteAt": "c2", "src": "AAP · NIH MedlinePlus", "captions": ["Sabi ng AAP, three baths a week sa first year niya, pwede nang sapat.", "Sa MedlinePlus naman, every three days.", "Mas madalas pa diyan, pwedeng matuyo ang skin niya."]}
```

#### `toptail`: wash days in between: a whole smiling baby girl (bow) lying on a towel; at each spot's beat a washcloth glides there, a ring draws round her face, neck, hands or bottom and its label pops outside on a leader line; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `spots` | 1-4 of `{"spot": face / neck / hands / bottom, "label": up to 10, "at"}`. |
| `note` / `noteAt` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "nobath", "type": "toptail", "title": "Walang *paligo* days?", "spots": [{"spot": "face", "label": "Mukha", "at": "c1"}, {"spot": "neck", "label": "Leeg", "at": "c1+0.8"}, {"spot": "hands", "label": "Kamay", "at": "c1+1.6"}, {"spot": "bottom", "label": "Pwet", "at": "c1+2.4"}], "note": "May pusod pa? Sponge bath muna", "noteAt": "c4", "src": "NHS · AAP HealthyChildren.org", "captions": ["Sa mga araw na walang paligo,", "hugasan lang ang mukha, leeg, kamay at pwet niya.", "Tawag dito ng NHS, top and tail.", "Kaya kay Kyra, top and tail lang muna.", "Kung hindi pa natatanggal ang pusod, sponge bath muna,", "kadalasan hanggang one or two weeks old, sabi ng AAP."]}
```

#### `elbowdip`: how to: a tub under a tap (a blue then a red drop fall), an elbow dips in and ripples spread, a warm gauge's needle swings to the middle; numbered rows with a moving icon (`tap`, `elbow`, `soap`, `towel`) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1-4 of `{"icon", "text": up to 34, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "water", "type": "elbowdip", "title": "Paano? *Warm, hindi hot*", "rows": [{"icon": "tap", "text": "Cold muna, saka hot, haluin", "at": "c0+0.4"}, {"icon": "elbow", "text": "I-test sa wrist o elbow mo", "at": "c1"}, {"icon": "soap", "text": "Tubig lang o mild baby cleanser", "at": "c2"}, {"icon": "towel", "text": "Pat dry, lalo sa singit-singit", "at": "c3"}], "src": "NHS · AAP HealthyChildren.org", "captions": ["Sa paligo: cold water muna, saka hot, tapos haluin para walang mainit na parte.", "I-test gamit ang wrist o elbow mo. Dapat warm, hindi hot.", "Tubig lang, o konting mild na baby cleanser.", "Tapos i-pat dry, lalo na sa mga singit-singit ng skin niya."]}
```

#### `handstay`: never leave her: a tiled bathroom, the baby girl (bow) in a tub with a grown-up's hand on her shoulder, a towel on a rail within reach, a door with a red X drawn at xAt; rows with a moving icon (`hand`, `towel`, `door`) at their beats, red-tinted for `"no": true`; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `xAt` | When the X over the door draws. |
| `rows` | 1-3 of `{"icon", "text": up to 34, "no", "at"}`. |
| `src` | Up to 40. |

```json
{"id": "safe", "type": "handstay", "title": "Huwag siyang *iwan*", "xAt": "c0+0.4", "rows": [{"icon": "door", "text": "Huwag iwan, kahit isang segundo", "no": true, "at": "c0+0.8"}, {"icon": "towel", "text": "Towel at gamit, abot-kamay na", "at": "c1"}, {"icon": "hand", "text": "Laging may isang kamay sa kanya", "at": "c2"}], "src": "NHS · AAP · NIH MedlinePlus", "captions": ["Pinakaimportante: huwag siyang iwan sa paligo, kahit isang segundo.", "Ihanda na ang towel at lahat ng gamit bago magsimula,", "para laging may isang kamay ka sa kanya, sabi ng AAP."]}
```

#### `tubtiers`: when to get help: a tile-blue board with one to three tier cards with a coloured left band (`talk` teal, `now` amber, `er` red) and rows with a round bobbing icon badge (`rash`, `blister`, `burn`, `palm`, `unsure`) (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1-3 of `{"label": up to 22, "tone", "at", "rows": 1-2 of {"icon", "text": up to 34, "at"}}`. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "tubtiers", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "rash", "text": "Rash na hindi gumagaling", "at": "c0+0.3"}, {"icon": "blister", "text": "Paltos, nana o madilaw na langib", "at": "c1+0.4"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c2", "rows": [{"icon": "burn", "text": "Napaso ng mainit na tubig", "at": "c2+0.3"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c3", "rows": [{"icon": "palm", "text": "Paso: palad o mas malaki", "at": "c3+0.3"}, {"icon": "unsure", "text": "Di sigurado kung gaano kalala", "at": "c4+0.3"}]}], "src": "AAP · NIH MedlinePlus", "captions": ["Rash na hindi gumagaling,", "o may paltos, nana o madilaw na langib? Kausapin si pedia.", "Napaso siya ng mainit na tubig? Pedia agad.", "Kung kasing-laki ng palad mo o mas malaki ang paso,", "o hindi ka sigurado kung gaano kalala, emergency agad."]}
```

#### `bubblerefs`: the sources: a headline, a checked tag, pill cards that float up at their beats with a soap-bubble number badge that wobbles; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | MM/YYYY. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "bubblerefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.5"}, {"name": "NIH", "sub": "MedlinePlus", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, at MedlinePlus ng NIH.", "Links nasa description."]}
```

#### `towelcard`: the closing teal card; under it a dad (man) holds the baby girl (bow) wrapped in a hooded towel, hearts and bubbles float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "towelcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep229 components -->

<!-- ep231 components -->
#### `dilaq`: two-choice hook: a tag, the ask, a whole baby girl (bow) with her mouth open and a dashed leader to a round mouth close-up with a white tongue under a magnifier; two choice tags drop in (0.6, 0.9 s) and wobble; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12. |
| `ask` | Up to 24, `*teal*` markup. |
| `opts` | Exactly 2 choices, up to 14 characters each. |
| `chip` / `chipAt` | Up to 30; when it slams. |

```json
{"id": "hook", "type": "dilaq", "tag": "PUTING DILA", "ask": "Puti ang *dila* ni baby?", "opts": ["🥛 Gatas lang?", "🔎 Thrush?"], "chip": "2 tanong para may idea", "chipAt": "c1", "captions": ["May puti sa dila ni baby. Gatas lang ba, o thrush?", "Two questions lang, para may idea ka bago kausapin si pedia."]}
```

#### `dilapov`: the dad moment after a feed: a dad (man, a burp cloth on his shoulder) holds the baby girl (bow) who opens her mouth; at chipAt a dashed leader draws to a round mouth close-up with a white tongue; a name tag; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "dilapov", "name": "Kyra", "chip": "Bakit puti ang dila niya?", "chipAt": "c0+1.2", "stop": "Research muna", "stopAt": "c1", "captions": ["Pagkatapos dumede ni Kyra, I noticed na puti ang dila niya.", "Kaya nag-research muna ako."]}
```

#### `dilavs`: side by side: two cards, each a header, a small whole baby face with a leader to a round mouth close-up (`milk`: a white film on the tongue only; `thrush`: seven white spots drop onto the tongue, inner cheeks and lips, 0.15 s apart) and rows at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `cards` | Exactly 2: `label` (up to 14), `kind` (milk or thrush), `at`, `rows` (1-3 of `{"text": up to 24, "at"}`). |
| `src` | Up to 40. |

```json
{"id": "where", "type": "dilavs", "title": "Tanong 1: *saan?*", "cards": [{"label": "MALAMANG GATAS", "kind": "milk", "at": "c0+0.3", "rows": [{"text": "Dila lang ang puti", "at": "c1+0.5"}, {"text": "Normal sa milk diet", "at": "c2"}]}, {"label": "BAKA THRUSH", "kind": "thrush", "at": "c3", "rows": [{"text": "Pisngi, labi, gilagid", "at": "c3+1.4"}, {"text": "Parang cottage cheese", "at": "c4"}]}], "src": "AAP · NHS", "captions": ["First question: saan ang puti?", "Kung sa dila lang, sabi ng AAP, kadalasan hindi 'yan thrush.", "Normal 'yan sa milk diet, at nawawala pag nag-start na siya ng solids.", "Ang thrush, yeast infection sa bibig. Umaabot sa loob ng pisngi, labi o gilagid.", "At minsan, parang cottage cheese, sabi ng NHS."]}
```

#### `dilawipe`: the wipe test: two round mouth close-ups; at left.at a cloth on a fingertip wipes the milk tongue (a streak draws for 0.9 s) and the film fades; at right.at it wipes the thrush mouth, the spots stay and a tiny red dot shows; a label under each; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 28, `*teal*` markup. |
| `left` / `right` | `{"text": up to 30, "at"}`. |
| `note` / `noteAt` | Up to 32. |
| `src` | Up to 40. |

```json
{"id": "wipe", "type": "dilawipe", "title": "Tanong 2: *napupunasan?*", "left": {"text": "Natanggal: malamang gatas", "at": "c2"}, "right": {"text": "Naiwan: baka thrush", "at": "c3"}, "note": "Pwedeng dumugo 'pag pinunasan", "noteAt": "c4", "src": "AAP · NHS · NIH MedlinePlus", "captions": ["Second question: natatanggal ba 'pag pinunasan?", "Dahan-dahan lang ang pagpunas.", "Kung natanggal, malamang gatas lang 'yan.", "Kung hindi natatanggal, baka thrush.", "At ang thrush, pwedeng dumugo 'pag pinunasan."]}
```

#### `dilawhy`: what it means: seven small baby faces drop in (0.4 s, 0.12 s apart), a ring draws round one at ringAt and the big line pops; rows with a moving icon (clock, soap, feed, steth) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `big` / `ringAt` | Up to 24; when the ring draws. |
| `rows` | 1-4, each `icon`, `text` (up to 32), `at`. |
| `src` | Up to 40. |

```json
{"id": "thrush", "type": "dilawhy", "title": "Kung *thrush* nga?", "big": "1 sa 7 babies", "ringAt": "c0+0.8", "rows": [{"icon": "clock", "text": "Mas madalas: under 10 weeks", "at": "c1"}, {"icon": "soap", "text": "Bihirang dahil sa hygiene", "at": "c1+1.8"}, {"icon": "feed", "text": "Pwedeng ayaw dumede, maselan", "at": "c2"}, {"icon": "steth", "text": "Si pedia: kailangan ba ng gamot?", "at": "c3"}], "src": "NHS · AAP · NIH MedlinePlus", "captions": ["Common ang thrush: mga one in seven babies, sabi ng isang NHS hospital sa UK.", "Mas madalas sa under ten weeks, at bihirang dahil sa hygiene.", "Pwedeng ayaw niyang dumede o maselan siya, pero kadalasan, mild lang.", "Si pedia ang titingin at magsasabi kung kailangan ng gamot."]}
```

#### `dilamom`: breastfeeding: a mom (woman, long hair) holds the sleeping baby girl (bow), a round swap arrow draws between them (0.8-1.3 s) then turns, a clean bottle and pacifier sparkle on a shelf; rows with a moving icon (swap, sore, both, clean) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `rows` | 1-4, each `icon`, `text` (up to 32), `at`. |
| `src` | Up to 40. |

```json
{"id": "mom", "type": "dilamom", "title": "Breastfed? *Mommy rin*", "rows": [{"icon": "swap", "text": "Nagpapasahan si mommy at baby", "at": "c0+0.6"}, {"icon": "sore", "text": "Sore nipple? Sabihin sa doctor", "at": "c1"}, {"icon": "both", "text": "Sabay gamutin, walang pasahan", "at": "c3"}, {"icon": "clean", "text": "Bote, tsupon: linis + sterilize", "at": "c4"}], "src": "NIH MedlinePlus · NHS", "captions": ["Kung breastfed si baby, pwedeng magpasahan ng thrush si mommy at si baby.", "Pink na pink, may crack, o masakit ang nipple habang nagpapadede?", "Sabihin din sa doctor.", "Kung pareho silang may thrush, sabay silang gagamutin.", "At ang bote at tsupon, linisin at i-sterilize."]}
```

#### `dilatiers`: when to get help: a pink board with one to three tier cards with a coloured left band (talk teal, now amber, er red) and rows with a round bobbing icon badge (patch, blood, feed, diaper, drymouth, sick); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, `*teal*` markup. |
| `groups` | 1-3: `label` (up to 22), `tone` (talk, now, er), `at`, `rows` (1-3, each `icon`, `text` up to 34, `at`). |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "dilatiers", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "patch", "text": "Puti sa loob ng pisngi o labi", "at": "c0+0.3"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c1", "rows": [{"icon": "blood", "text": "May dugo sa bibig", "at": "c1+0.3"}, {"icon": "feed", "text": "Mas kaunti ang dede kaysa dati", "at": "c1+1.6"}]}, {"label": "PEDIA O ER, NGAYON NA", "tone": "er", "at": "c2", "rows": [{"icon": "diaper", "text": "Walang ihi 8+ hours, dark ihi", "at": "c2+0.3"}, {"icon": "drymouth", "text": "Tuyong-tuyo ang bibig, walang luha", "at": "c3"}, {"icon": "sick", "text": "Mukhang very sick si baby", "at": "c4"}]}], "src": "AAP HealthyChildren.org · NIH MedlinePlus", "captions": ["Puting patches sa loob ng pisngi o labi? Kausapin si pedia.", "May dugo sa bibig, o mas kaunti ang dede niya kaysa dati? Pedia agad.", "Walang ihi in more than eight hours, dark na ihi,", "tuyong-tuyo ang bibig at walang luha?", "O mukhang very sick si baby?", {"say": "Pedia o E R, ngayon na.", "show": "Pedia o ER, ngayon na."}]}
```

#### `dilarefs`: the sources: a headline, a "📚 MGA PINAGBATAYAN · checked MM/YYYY" tag, cards that rise at their beats with a milk-drop number badge that wobbles; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | "MM/YYYY". |
| `refs` | 1-4, each `name` (up to 18), `sub` (up to 20), `at`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "dilarefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.5"}, {"name": "NIH", "sub": "MedlinePlus", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, at MedlinePlus ng NIH.", "Links nasa description."]}
```

#### `dilacard`: the closing teal card; under it a dad (man) holds the smiling baby girl (bow) on his shoulder, hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, `*amber*` markup, "at"}`. |

```json
{"id": "pedia", "type": "dilacard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep231 components -->

<!-- ep232 components -->
#### `sapatq`: hook: a tag, the ask, a hungry baby girl (bow, round open mouth) beside a tall milk gauge that fills (0.4-1.2 s) under a bobbing "?"; three check tags drop in (0.6, 0.9, 1.2 s); a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12. |
| `ask` | Up to 24, `*teal*` markup. |
| `checks` | Exactly 3 tags, up to 12 characters each. |
| `chip` / `chipAt` | Up to 30; when it slams. |

```json
{"id": "hook", "type": "sapatq", "tag": "BUSOG BA?", "ask": "Sapat ba ang *dede*?", "checks": ["🍼 Feeds", "🧷 Diapers", "⚖️ Timbang"], "chip": "3 signs na pwedeng bantayan", "chipAt": "c1", "captions": ["Sapat ba ang dede ni baby? Paano mo malalaman?", "May three signs na pwede mong bantayan: feeds, diapers at timbang."]}
```

#### `sapatpov`: the dad moment at night: a window with a moon and twinkling stars, a wall clock at 3 AM whose minute hand turns from 0.6 s, a dad (man) rocking the sleeping baby girl (bow); a thought bubble's three dots drop in before chipAt; a name tag; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "sapatpov", "name": "Kyra", "chip": "Busog na ba siya?", "chipAt": "c0+1.2", "stop": "Research muna", "stopAt": "c1", "captions": ["Nung first week ni Kyra, every feed, pareho lagi ang tanong ko.", "Busog na ba siya? Kaya nag-research ako."]}
```

#### `sapatcue`: hunger cues: a 2x2 grid of tiles with a moving doodle (`hand`: a hand bobs to her mouth, `turn`: her head turns to a bottle, `lips`: her tongue licks, `fist`: a fist squeezes) at their beats; a red late-sign banner slams at lateAt and shakes; a dashed BUSOG strip with chips at fullAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `cues` | 1-4 of `{"icon", "text": up to 26, "at"}`. |
| `late` / `lateAt` | Up to 30. |
| `full` / `fullAt` | Optional, 1-3 chips up to 18. |
| `src` | Up to 40. |

```json
{"id": "cues", "type": "sapatcue", "title": "Sign 1: *feeds*", "cues": [{"icon": "hand", "text": "Kamay sa bibig", "at": "c1"}, {"icon": "turn", "text": "Lumilingon sa dede o bote", "at": "c1+1.3"}, {"icon": "lips", "text": "Nagla-lick ng lips", "at": "c2"}, {"icon": "fist", "text": "Nakakuyom ang kamay", "at": "c2+1.3"}], "late": "Iyak = madalas late sign na", "lateAt": "c3", "full": ["Sarado ang bibig", "Umiiwas", "Relaxed na kamay"], "fullAt": "c4", "src": "CDC", "captions": ["Sign one: ang feeds. Bago pa umiyak, nagsasabi na si baby na gutom siya.", "Kamay sa bibig, lumilingon sa dede o bote,", "nagla-lick ng lips, o nakakuyom ang kamay.", "Ayon sa CDC, ang iyak ay often a late sign na ng gutom.", "Pag busog na, sinasara niya ang bibig, umiiwas, at relaxed na ang kamay."]}
```

#### `sapatfeed`: feeds a day: a twenty-four-hour dial (sun on top, moon below), ten milk drops drop onto the rim (0.5 s, 0.15 s apart), a rim pointer sweeps round from 2.2 s and the big count pops at 2.1 s; rows with a moving icon (`clock`, `moon`, `ear`) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `big` | Up to 10. |
| `rows` | 1-3 of `{"icon", "text": up to 30, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "feeds", "type": "sapatfeed", "title": "Ilang *feeds* a day?", "big": "8–12", "rows": [{"icon": "clock", "text": "8–12 feeds kada 24 hours", "at": "c1"}, {"icon": "moon", "text": "Every 1–3 hours, pati gabi", "at": "c1+2"}, {"icon": "ear", "text": "Naririnig siyang lumulunok", "at": "c2"}], "src": "CDC · AAP · NHS", "captions": ["Sa breastfed newborn, normal ang eight to twelve feeds in twenty-four hours,", {"say": "sabi ng CDC at AAP. Minsan every one to three hours, pati sa /ɡɐˈbi/.", "show": "sabi ng CDC at AAP. Minsan every one to three hours, pati sa gabi."}, "At nakikita at naririnig mo siyang lumulunok habang dumedede."]}
```

#### `sapatdiaper`: diaper count: two or three day columns; up to six wet diapers (a blue drop) in two rows, then poops (dark, or yellow on a `goal` column) drop in 0.12 s apart from 0.3 s after the column, `extra` adds dashed maybe ones to both; a note per column; a pale-pee chip at peeAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `days` | 2-3 of `{"label": up to 10, "wet": 0-6, "poop": 0-4, "extra": 0-2, "goal": bool, "note": up to 18, "at"}` (wet + extra up to 6, poop + extra up to 4). |
| `pee` / `peeAt` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "diapers", "type": "sapatdiaper", "title": "Sign 2: *diapers*", "days": [{"label": "Day 1–2", "wet": 2, "poop": 1, "extra": 1, "note": "2–3 wet sa 48 hrs", "at": "c1"}, {"label": "Day 5+", "wet": 6, "poop": 3, "goal": true, "note": "6+ wet · 3+ pupu", "at": "c2"}], "pee": "Maputla o halos walang kulay", "peeAt": "c4", "src": "NHS · CDC · AAP", "captions": ["Sign two: bilangin ang diapers.", "Sa first two days, two or three wet diapers lang. Normal 'yan.", "Pero by day five, dapat six or more wet diapers na kada araw,", "at kahit three na pupu kada araw.", "Ang ihi, maputla o halos walang kulay, sabi ng AAP.", "At ang pupu, nagiging yellow within the first week."]}
```

#### `sapatweigh`: weight: a baby girl (bow) on a baby scale beside a chart; a dashed birth-weight line, a curve that draws from 0.6 s for 1.2 s, dips (the dip label pops at 1.2 s) and climbs back; a flag drops at flagAt with its label; rows with a moving icon (`dip`, `flag`, `steth`) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `dip` | Up to 12. |
| `flag` / `flagAt` | Up to 12. |
| `rows` | 1-3 of `{"icon", "text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "weight", "type": "sapatweigh", "title": "Sign 3: *timbang*", "dip": "max 8–10%", "flag": "Day 10–14", "flagAt": "c4", "rows": [{"icon": "dip", "text": "Normal pumayat nang kaunti", "at": "c2"}, {"icon": "flag", "text": "Balik sa birth weight: day 10–14", "at": "c4+0.6"}, {"icon": "steth", "text": "Checkup within 48 hrs pag-uwi", "at": "c5"}], "src": "AAP · CDC", "captions": ["Sign three: ang timbang.", "Normal na pumayat nang kaunti si baby sa first few days.", "Sabi ng AAP, ang bawas ay hindi dapat lumampas", "sa eight to ten percent ng birth weight.", "At sabi ng CDC, balik na dapat siya sa birth weight by day ten to fourteen.", "Kaya ang first checkup, within forty-eight hours pag-uwi galing ospital."]}
```

#### `sapattiers`: when to get help: one to three ticket cards with a coloured header and a punched hole (`talk` teal, `now` amber, `er` red) and rows with a square icon badge that tilts (`chat`, `diaper`, `scale`, `bottle`, `drymouth`, `spot`, `sleepy`); a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, `*teal*` markup. |
| `groups` | 1-3 of `{"label": up to 22, "tone", "at", "rows": 1-3 of {"icon", "text": up to 34, "at"}}`. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "sapattiers", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "chat", "text": "May tanong sa dede? Itanong early", "at": "c0+0.3"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c1", "rows": [{"icon": "diaper", "text": "Day 5: kulang sa 6 wet o 3 pupu", "at": "c1+0.3"}, {"icon": "scale", "text": "Pumapayat pa rin after day 5", "at": "c2"}, {"icon": "bottle", "text": "Kulang sa 8 feeds, most days", "at": "c3"}]}, {"label": "PEDIA O ER, NGAYON NA", "tone": "er", "at": "c4", "rows": [{"icon": "drymouth", "text": "Tuyong bibig, kaunting luha", "at": "c4+0.3"}, {"icon": "spot", "text": "Lubog ang bunbunan", "at": "c4+1.6"}, {"icon": "sleepy", "text": "Sobrang antok, 1–2 ihi a day", "at": "c5"}]}], "src": "NHS · CDC · AAP HealthyChildren.org", "captions": ["May tanong sa pagpapadede? Magtanong early kay pedia.", "By day five, kulang sa six wet diapers o three na pupu?", "Pumapayat pa rin after day five,", "o kulang sa eight feeds a day, most days? Pedia agad.", "Tuyong bibig, kaunting luha, o lubog ang bunbunan?", "Sobrang antok, o one or two times lang umiihi in a day?", {"say": "Pedia o E R, ngayon na.", "show": "Pedia o ER, ngayon na."}]}
```

#### `sapatrefs`: the sources: a headline, a checked tag, cards that rise at their beats with a little bottle number badge that tips; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | MM/YYYY. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "sapatrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "CDC", "sub": "cdc.gov", "at": "c1"}, {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1+0.5"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "CDC, AAP, at NHS.", "Links nasa description."]}
```

#### `sapatcard`: the closing teal card; under it a mom (woman) holds the sleeping baby girl (bow) beside a dad (man), both sway, hearts float up from 1.2 s every 1.6 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "sapatcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep232 components -->

<!-- ep235 components -->
#### `puyatq`: question hook: a tag, the question; two panels, ARAW (sun, the baby girl (bow) asleep on her back in a bare crib, z's float) and GABI (moon, twinkling stars, the same baby wide awake); at flipAt a curved arrow draws from day to night for 0.5 s; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12. |
| `ask` | Up to 26, `*teal*` markup. |
| `flipAt` | When the day-to-night arrow draws. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "puyatq", "tag": "BALIKTAD?", "ask": "Gising buong *gabi?*", "flipAt": "c1", "chip": "AAP: usually temporary", "chipAt": "c1+1.4", "captions": [{"say": "Tulog si baby buong araw, pero gising na gising pagdating ng /ɡɐˈbi/?", "show": "Tulog si baby buong araw, pero gising na gising pagdating ng gabi?"}, "May tawag diyan: day-night reversal. At sabi ng AAP, usually temporary lang."]}
```

#### `puyatpov`: the dad moment: a dark room at night, a window with the moon, a wall clock at 2:00 AM; a sleepy dad (man, droopy eyes, head nodding, idle) holds the wide-awake baby girl (bow); a name tag; his chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "puyatpov", "name": "Kyra", "chip": "Bakit baliktad?", "chipAt": "c1+1.2", "stop": "Research muna", "stopAt": "c2", "captions": ["One month pa lang si Kyra.", "Two AM, gising na gising siya. Ako, antok na antok.", "Kaya nag-research ako kung bakit."]}
```

#### `puyatwomb`: why: two panels, a pregnant mom (woman) walking under the sun with a round inset of the curled baby asleep, and the mom resting in an armchair under the moon with the inset baby awake and kicking (idle); rows with a moving icon (walk, rest, clock) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1-3 of `{"icon": walk|rest|clock, "text": up to 36, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "puyatwomb", "title": "Bakit *baliktad?*", "rows": [{"icon": "walk", "text": "Galaw ni mommy sa araw: pampatulog", "at": "c1"}, {"icon": "rest", "text": "Pahinga si mommy: gising si baby", "at": "c2"}, {"icon": "clock", "text": "Dala niya 'yan paglabas", "at": "c3"}], "src": "AboutKidsHealth · AAP", "captions": ["Bakit? Sabi ng AboutKidsHealth, dala niya 'to mula sa tiyan.", "Sa tiyan, nakakatulog siya sa galaw ni mommy sa araw,", {"say": "tapos mas active siya sa /ɡɐˈbi/, habang nagpapahinga si mommy.", "show": "tapos mas active siya sa gabi, habang nagpapahinga si mommy."}, "Paglabas, dala pa rin niya 'yan. Kaya tip ng AAP: i-set ang body clock niya."]}
```

#### `puyatsun`: daytime: a window whose curtains slide open at openAt (0.6 s) onto a sunny sky, the sun's rays turn (idle), the baby girl (bow) sits on a mat shaking a rattle (idle); rows with a moving icon (sun, talk, noise, walk) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `openAt` | When the curtains open (default 0.5 s). |
| `rows` | 1-4 of `{"icon": sun|talk|noise|walk, "text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "day", "type": "puyatsun", "title": "Sa araw: *maliwanag*", "openAt": "c0+0.5", "rows": [{"icon": "sun", "text": "Bukas ang kurtina, maliwanag", "at": "c0+1"}, {"icon": "talk", "text": "Kwentuhan at laro 'pag gising", "at": "c1"}, {"icon": "noise", "text": "Normal na ingay? Okay lang", "at": "c2"}, {"icon": "walk", "text": "Lakad sa daylight, may lilim", "at": "c3"}], "src": "NHS · AAP · AboutKidsHealth", "captions": ["Step one: sa araw, buksan ang kurtina para maliwanag.", "'Pag gising siya, kausapin at laruin, lalo na sa daytime feeds.", "Ang normal na ingay sa bahay, okay lang kahit tulog siya.", "At pwede ang lakad sa daylight, basta may lilim."]}
```

#### `puyatmoon`: night-time: a dark room, a window with the moon and stars, a lamp whose glow dims at dimAt (0.8 s), the baby girl (bow) asleep on her back in a bare crib, z's float (idle); rows with a moving icon (lamp, feed, noplay, diaper) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `dimAt` | When the lamp dims (default 0.6 s). |
| `rows` | 1-4 of `{"icon": lamp|feed|noplay|diaper, "text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "night", "type": "puyatmoon", "title": "Sa gabi: *dim at tahimik*", "dimAt": "c0+0.6", "rows": [{"icon": "lamp", "text": "Dim ang ilaw, mahinang boses", "at": "c0+1.2"}, {"icon": "feed", "text": "Dede at burp, tapos higa agad", "at": "c1"}, {"icon": "diaper", "text": "Palit lang kung kailangan", "at": "c1+1.4"}, {"icon": "noplay", "text": "Walang laro sa gabi", "at": "c2"}], "src": "NHS · AAP", "captions": [{"say": "Step two: sa /ɡɐˈbi/, dim ang ilaw, mahina ang boses.", "show": "Step two: sa gabi, dim ang ilaw, mahina ang boses."}, "Dede, burp, palit lang kung kailangan, tapos higa agad.", {"say": "Walang laro, para unti-unti niyang matutunan na pang-tulog ang /ɡɐˈbi/.", "show": "Walang laro, para unti-unti niyang matutunan na pang-tulog ang gabi."}]}
```

#### `puyatnap`: don't keep her awake: a red X card (the baby girl (bow) crying, an overtired meter fills 0.4 s after its beat for 1.2 s) and a teal check card (a mom (woman) on a sofa next to a bassinet where the baby sleeps on her back); a safe-sleep strip at stripAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `no` / `ok` | `{"text": up to 30, "at"}` each: the red X card and the teal check card. |
| `strip` / `stripAt` | Up to 40. |
| `src` | Up to 40. |

```json
{"id": "nap", "type": "puyatnap", "title": "Huwag *puyatin* sa araw", "no": {"text": "Puyat kahit antok? Overtired", "at": "c1"}, "ok": {"text": "Nap sa sala, may kasama", "at": "c3"}, "strip": "Tihaya · sariling higaan · kasama ka", "stripAt": "c5", "src": "AboutKidsHealth · AAP · NHS", "captions": ["Pero huwag siyang puyatin sa araw kapag antok na siya.", "Sabi ng AboutKidsHealth, magiging overtired siya,", "at lalo pang mahihirapang matulog.", "Sa araw, pwede ang nap sa living room na may kasama.", {"say": "Ang tahimik na kwarto, para sa /ɡɐˈbi/.", "show": "Ang tahimik na kwarto, para sa gabi."}, "Basta laging nakatihaya, sa sariling higaan, at sa kwartong kasama ka."]}
```

#### `puyatweeks`: when it gets better: a 0-6 month track draws from 0.4 s for 1 s; at each mark's beat a pin drops at month m and a row pops in with its label, a 24-hour day/night strip with sleep blocks (bits: scattered, some: longer at night, night: a long night stretch) and its text; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `marks` | 2-3 of `{"m": 0-6, "label": up to 10, "text": up to 22, "pattern": bits|some|night, "at"}`; the last one is teal. |
| `note` / `noteAt` | Up to 34. |
| `src` | Up to 40. |

```json
{"id": "when", "type": "puyatweeks", "title": "Kailan *aayos?*", "marks": [{"m": 0, "label": "Newborn", "text": "16–18 hrs, putol-putol", "pattern": "bits", "at": "c1"}, {"m": 3, "label": "~3 mo", "text": "Mas predictable na", "pattern": "some", "at": "c3"}, {"m": 4, "label": "~4 mo", "text": "Regular sleep cycles", "pattern": "night", "at": "c4"}], "note": "Gising para dumede? Normal 'yan", "noteAt": "c5", "src": "AAP · NHS · AboutKidsHealth", "captions": ["Kailan aayos?", "Ang newborn, around sixteen to eighteen hours natutulog,", "pero madalas one to two hours lang bawat tulog.", "By around three months, mas predictable na ang tulog ng maraming baby,", "at around four months, may regular sleep cycles na, sabi ng AAP.", {"say": "Pero normal pa rin ang gising sa /ɡɐˈbi/ para dumede, sabi ng NHS.", "show": "Pero normal pa rin ang gising sa gabi para dumede, sabi ng NHS."}]}
```

#### `puyattier`: when to get help: one to three pillow-shaped tier cards (a coloured top band with a moon: talk teal, now amber, er red) and rows with a round icon badge that bobs (sleep, routine, wake, worry); a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1-3 of `{"label": up to 22, "tone": talk|now|er, "at", "rows": 1-3 of {"icon": sleep|routine|wake|worry, "text": up to 32, "at"}}`. |
| `note` / `noteAt` | Up to 42. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "puyattier", "title": "Kailan kay *pedia?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "sleep", "text": "Hirap pa rin sa tulog", "at": "c1"}, {"icon": "routine", "text": "Kailangan ng routine tips", "at": "c1+1.6"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c2", "rows": [{"icon": "wake", "text": "Hirap gisingin o 'di magising", "at": "c2+0.6"}]}], "note": "May worry? Itanong agad kay pedia", "noteAt": "c3", "src": "NHS", "captions": ["Kailan kakausapin si pedia?", "Kung hirap pa rin sa tulog si baby, o kailangan mo ng tips sa routine.", "Pero kung hirap siyang gisingin, o hindi magising, emergency agad.", "At kung nag-aalala ka sa kahit anong sintomas, itanong agad kay pedia."]}
```

#### `puyatrefs`: the sources: a headline, a checked tag, cards that drop in at their beats with a star badge that twinkles; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | `MM/YYYY`. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "puyatrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.5"}, {"name": "AboutKidsHealth", "sub": "SickKids", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, at AboutKidsHealth.", "Links nasa description."]}
```

#### `puyatcard`: the closing teal card; under it a calm night bedroom: a dad (man) and a mom (woman) smile beside a bare crib where the baby girl (bow) sleeps on her back, stars twinkle; hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "puyatcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep235 components -->

<!-- ep234 components -->
#### `layoq`: bold-claim hook: a tag, the claim; a doorway where a mom (woman) waves bye, the baby girl (bow) sitting on a mat crying (tears drop, idle); at heartAt a dashed line draws between them for 0.5 s, a heart pops and pulses and she calms to a smile; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12. |
| `ask` | Up to 26, `*teal*` markup. |
| `heartAt` | When the line and heart appear. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "layoq", "tag": "BYE-BYE?", "ask": "Iyak 'pag *umalis* ka?", "heartAt": "c1", "chip": "NHS: sign ng bonding", "chipAt": "c1+1.4", "captions": ["Umiiyak si baby every time na umaalis ka? Kahit saglit lang?", "Usually, good sign 'yan. Sabi ng NHS, sign 'yan ng magandang bonding ninyo."]}
```

#### `layopov`: the dad moment: a front door with a dad (man, a backpack) waving (idle), a mom (woman) holding the sleeping baby girl (bow), a wall calendar page "1 MO"; thought dots drop in before chipAt; a name tag; his chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "layopov", "name": "Kyra", "chip": "Iiyak din kaya siya?", "chipAt": "c1+1.5", "stop": "Research muna", "stopAt": "c2", "captions": ["One month pa lang si Kyra.", "Pero sabi ng barkada, iiyak daw siya balang araw tuwing aalis ako.", "Kaya nag-research na ako in advance."]}
```

#### `layoage`: when: a 0-36 month track with year ticks; a hump curve draws from 0.4 s for 1.4 s; at each mark's beat a pin drops at month `m` with its label, a little baby face slides to it and a card pops into a 2x2 grid below; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `marks` | 2-4 of `{"m": 0-36, "label": up to 8, "text": up to 20, "at"}`; the last one is teal. |
| `src` | Up to 40. |

```json
{"id": "when", "type": "layoage", "title": "Kailan *nagsisimula?*", "marks": [{"m": 4.5, "label": "4–5 mo", "text": "Pwedeng magsimula", "at": "c1"}, {"m": 9, "label": "~9 mo", "text": "Mas lumalakas", "at": "c2"}, {"m": 24, "label": "~2 yrs", "text": "Madalas nawawala", "at": "c3"}, {"m": 36, "label": "3 yrs", "text": "Minsan hanggang 3", "at": "c4"}], "src": "AAP · MedlinePlus · NHS", "captions": ["Kailan ito? Sabi ng AAP, pwedeng magsimula", "as early as four to five months,", "pero mas lumalakas siya around nine months.", "Madalas nawawala around two years old.", "Sa iba, umaabot hanggang three, sabi ng NHS."]}
```

#### `layowhy`: why: a whole sitting baby girl (bow) looking at a half-open door that swings (idle), a dashed thought bubble with a dad's whole face peeking and a bobbing "?"; rows with a moving icon (`eye` blinks, `door` swings, `heart` pulses) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1-3 of `{"icon", "text": up to 36, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "layowhy", "title": "Bakit *umiiyak?*", "rows": [{"icon": "eye", "text": "Alam na niya: nandiyan ka pa rin", "at": "c1"}, {"icon": "door", "text": "Pero 'di pa niya alam na babalik ka", "at": "c2"}, {"icon": "heart", "text": "Normal stage, walang guilt", "at": "c4"}], "src": "AAP · NHS · MedlinePlus", "captions": ["Bakit? Sabi ng AAP, nagsisimula ito 'pag na-gets na ni baby", "na nandiyan ka pa rin kahit hindi ka niya nakikita.", "Pero hindi pa niya alam na babalik ka,", "kaya hindi siya feel safe 'pag wala ka.", "Normal stage 'to ng paglaki, kaya walang dapat i-guilty."]}
```

#### `layopeek`: practice: a dad (man) plays peek-a-boo with the baby girl (bow) on a mat, his hands drop from his face every 1.6 s from 0.6 s with a BOO! while she giggles (idle); rows with a moving icon (`peek` hands part, `voice` sound rings, `clock` a bar fills once 0.4 s after its row for 1 s); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1-3 of `{"icon", "text": up to 34, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "practice", "type": "layopeek", "title": "Step 1: *practice*", "rows": [{"icon": "peek", "text": "Peek-a-boo: lagi kang bumabalik", "at": "c1"}, {"icon": "voice", "text": "Labas ng kwarto? Magsalita ka", "at": "c2"}, {"icon": "clock", "text": "Ilang minuto muna, tapos pahabain", "at": "c3"}], "src": "NHS", "captions": ["Paano tutulungan si baby? Una, i-practice.", "Laro kayo ng peek-a-boo, para makita niyang lagi kang bumabalik.", "'Pag lalabas ka ng kwarto, magsalita ka, para marinig ka pa rin niya.", "At mag-start sa ilang minuto lang, kasama ang taong kilala niya.", "Tapos pahabain unti-unti."]}
```

#### `layobye`: the goodbye: a door (ajar, a waving hand) and a wall clock; at closeAt the door swings shut and the clock's hand turns until backAt, when the door opens and a heart pops; numbered steps with a moving icon (`hug`, `wave`, `back`) at their beats; a tip at tipAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `steps` | 1-3 of `{"icon", "text": up to 32, "at"}`. |
| `closeAt` / `backAt` | Door shuts / opens again. |
| `tip` / `tipAt` | Up to 38. |
| `src` | Up to 40. |

```json
{"id": "goodbye", "type": "layobye", "title": "Step 2: *ang goodbye*", "steps": [{"icon": "hug", "text": "Short and sweet, same routine", "at": "c1"}, {"icon": "wave", "text": "Smile at kaway, confident", "at": "c2"}, {"icon": "back", "text": "Bumalik kung kailan mo sinabi", "at": "c4"}], "closeAt": "c3", "backAt": "c4", "tip": "Gutom, pagod, may sakit? Mas mahirap", "tipAt": "c5", "src": "AAP · NHS", "captions": ["Pangalawa, ang goodbye.", "Short and sweet, same routine every time, sabi ng AAP.", "Smile at kumaway nang confident,", "kasi nararamdaman ni baby ang tension mo, sabi ng NHS.", "Bumalik ka kung kailan mo sinabi. Dito nabubuo ang tiwala niya.", "Mas mahirap ang goodbye 'pag gutom, pagod o may sakit siya.", "Sa ganung araw, lalo pang paikliin."]}
```

#### `layotier`: when to get help: one to three door-shaped tier cards (a coloured door panel with a knob: `talk` teal, `now` amber, `er` red) and rows with a round icon badge that swings (`cry`, `long`, `weeks`, `age`, `worry`); a note at noteAt; a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1-3 of `{"label": up to 22, "tone", "at", "rows": 1-4 of {"icon", "text": up to 34, "at"}}`. |
| `note` / `noteAt` | Up to 42. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "layotier", "title": "Kailan kay *pedia?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "cry", "text": "Sobrang distressed si baby", "at": "c1"}, {"icon": "long", "text": "Matagal umiiyak after mo umalis", "at": "c2"}, {"icon": "weeks", "text": "Ilang linggo na itong ganito", "at": "c3"}, {"icon": "age", "text": "Severe pa rin after 2 years old", "at": "c3+2.2"}]}], "note": "May worry? Itanong kay pedia", "noteAt": "c4", "src": "NHS · MedlinePlus · AAP HealthyChildren.org", "captions": ["Kailan kakausapin si pedia?", "Kung sobrang distressed si baby,", "o matagal pa ring umiiyak after mo umalis,", "kung ilang linggo na itong ganito, o severe pa rin after two years old.", "At kahit anong worry mo, pwede mong itanong kay pedia."]}
```

#### `layorefs`: the sources: a headline, a checked tag, cards that drop in at their beats with a door-hanger number badge that swings; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | MM/YYYY. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "layorefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.5"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, at MedlinePlus.", "Links nasa description."]}
```

#### `layocard`: the closing teal card; under it a dad (man) comes home through an open door with his arms open to a mom (woman) holding the baby girl (bow) who reaches for him; hearts float up from 1.2 s every 1.6 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "layocard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep234 components -->

<!-- ep239 components -->
#### `sakq`: the belief hook: a tag, the belief as a question; a rainy window, a sniffly mom (woman, red nose, tissue) holding the whole baby girl (bow) with little germs drifting by, Lola (a woman, grey bun, glasses) raising a wagging finger; two empty MYTH / FACT tags swing in at optsAt. Never shows the verdict. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22. |
| `ask` | Up to 28, `*teal*` markup. |
| `optsAt` | When the two labels swing in. |

```json
{"id": "hook", "type": "sakq", "tag": "SABI NG MATATANDA", "ask": "May sakit si *Mommy?*", "optsAt": "c2", "captions": ["\"Huwag munang magpadede 'pag may sipon ka,", "mahahawa si baby sa gatas!\"", "Narinig mo na ba 'to? Myth or fact?"]}
```

#### `sakwhy`: why people say it: two panels at their beats (mom (woman) holding the whole baby girl close while two germs bounce near them and a heart floats; Lola (woman) telling mom (woman) with a speech bubble holding a milk drop, a germ and a ? that pulses); a note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | Exactly 2 of `{"text": up to 22, "at"}`. |
| `note` / `noteAt` | Up to 30. |

```json
{"id": "why", "type": "sakwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Protektahan si baby", "at": "c0+0.6"}, {"text": "Akala: sakit sa gatas", "at": "c1"}], "note": "Pero tama ba?", "noteAt": "c2+0.8", "captions": ["Gets ko why sinasabi 'to. Gusto lang protektahan si baby.", "Ang worry, na dumadaan ang sakit sa gatas ni Mommy.", "Makes sense, 'di ba? Pero tama ba?"]}
```

#### `sakcheck`: what the sources say: mom (woman) holding the whole baby girl (bow), dashed lines to a round inset with a big milk drop (antibodies inside) where a germ flies in and bounces off (from 0.8 s, every 1.4 s); labels outside with leader lines; rows with a source chip; an empty verdict box at blankAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | 1-3 of `{"src": up to 12, "text": up to 30, "at"}`. |
| `blank` / `blankAt` | Up to 20. |

```json
{"id": "check", "type": "sakcheck", "title": "Sabi ng *research*", "rows": [{"src": "CDC", "text": "Flu: hindi dumadaan sa gatas", "at": "c0+0.8"}, {"src": "CDC", "text": "Kalat: ubo, bahing, salita", "at": "c1"}], "blank": "Verdict: ?", "blankAt": "c2+0.6", "captions": ["Sabi ng CDC, hindi naipapasa ang flu through breast milk.", "Kumakalat ito mainly through ubo, bahing at pagsasalita,", "at possible rin kung humawak ka ng bagay na may virus, tapos hinawakan ang bibig o ilong."]}
```

#### `sakshield`: the bonus: exactly two cards at their beats (shield: the baby girl's whole face inside a ring of antibodies that turns while a germ bounces off; fever: mom (woman, red nose) with a thermometer still holding the baby girl, a heart pulsing), each with a source chip; a note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `items` | Exactly 2 of `{"icon": "shield" | "fever", "text": up to 20, "src": up to 14, "at"}`. |
| `note` / `noteAt` | Up to 36. |

```json
{"id": "shield", "type": "sakshield", "title": "May *bonus* pa", "items": [{"icon": "shield", "text": "Antibodies sa gatas", "src": "AAP · CDC", "at": "c0+0.8"}, {"icon": "fever", "text": "Kahit may lagnat", "src": "AAP", "at": "c2"}], "note": "Tuloy lang ang dede", "noteAt": "c2+1.4", "captions": ["May bonus pa. Sabi ng AAP, dala ng gatas ang antibodies ni Mommy,", "na pwedeng mag-protect kay baby sa full-blown na infection.", "Kaya kahit may lagnat si Mommy, tuloy ang breastfeeding."]}
```

#### `sakstamp`: the verdict: two milk-drop tags labelled MYTH and FACT hang from a line on pegs and swing in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 28, `*teal*` markup. |
| `verdict` | `MYTH` or `FACT`. |
| `stampAt` | When the stamp lands. |
| `label` / `labelAt` | Up to 40. |
| `src` | Up to 40. |

```json
{"id": "verdict", "type": "sakstamp", "ask": "Bawal ba *magpadede?*", "verdict": "MYTH", "stampAt": "c1", "label": "Sipon o flu: *tuloy ang dede*", "labelAt": "c2", "src": "AAP · CDC", "captions": ["So, bawal ba talagang magpadede 'pag may sipon o flu si Mommy?", "Myth!", "Sa sipon o flu, pwedeng tuloy ang breastfeeding."]}
```

#### `sakdo`: how to do it: mom (woman) in a face mask holds the whole baby girl (bow) beside a table with a soap pump, bubbles rising (idle); rows with moving icons (wash: water drips over hands under a tap, mask: a face mask that bobs, pump: a bottle of mom's milk handed over that sways, ask: a speech bubble with a stethoscope and ? that pulses); a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `rows` | 1-4 of `{"icon": "wash" | "mask" | "pump" | "ask", "text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "sakdo", "title": "Paano *mag-ingat?*", "rows": [{"icon": "wash", "text": "Hugas-kamay bago hawakan si baby", "at": "c0+0.8"}, {"icon": "mask", "text": "Iba muna mag-alaga, o mag-mask", "at": "c2"}, {"icon": "pump", "text": "Sobrang sama? Ipa-bote ang gatas", "at": "c4"}, {"icon": "ask", "text": "Gamot? Tanungin muna ang doctor", "at": "c6"}], "src": "CDC · AAP · NHS", "captions": [{"say": "Paano mag-ingat? Mag-hugas ng kamay with soap /ˈbaɡo/ hawakan si baby,", "show": "Paano mag-ingat? Mag-hugas ng kamay with soap bago hawakan si baby,"}, "at tuwing umubo o bumahing ka sa kamay mo, sabi ng CDC.", "Kung may ibang healthy na kasama sa bahay, sila muna ang mag-alaga.", "Kung wala, mag-mask habang karga o pinapadede siya.", {"say": "Kung sobrang /saˈmaʔ/ ng pakiramdam mo, i-express ang gatas,", "show": "Kung sobrang sama ng pakiramdam mo, i-express ang gatas,"}, "at ibang healthy na tao ang magpa-bote kay baby.", {"say": "/ˈbaɡo/ uminom ng kahit anong gamot, sabihin sa doctor o pharmacist na nagpapa-breastfeed ka, sabi ng NHS.", "show": "Bago uminom ng kahit anong gamot, sabihin sa doctor o pharmacist na nagpapa-breastfeed ka, sabi ng NHS."}]}
```

#### `saktier`: when to get help: one to three cards with a coloured top band (teal talk, amber now, red er) with a mono label; rows with a round badge whose icon wiggles (worry, fever, nofeed, wake); a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, `*teal*` markup. |
| `groups` | 1-3 of `{"label": up to 24, "tone": "talk" | "now" | "er", "at", "rows": 1-3 of {"icon": "worry" | "fever" | "nofeed" | "wake", "text": up to 32, "at"}}`. |
| `src` | Up to 40. |

```json
{"id": "flags", "type": "saktier", "title": "Kailan *kikilos?*", "groups": [{"label": "KAUSAPIN ANG DOCTOR", "tone": "talk", "at": "c0", "rows": [{"icon": "worry", "text": "May ilang sakit na iba ang rules", "at": "c0+0.3"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c1", "rows": [{"icon": "fever", "text": "Wala pang 12 weeks, may lagnat", "at": "c1+0.3"}, {"icon": "nofeed", "text": "Ayaw dumede nang 8+ oras", "at": "c2"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c3", "rows": [{"icon": "wake", "text": "Hindi magising o mahinang sumuso", "at": "c3+0.3"}]}], "src": "AAP", "captions": ["May ilang sakit na iba ang rules, kaya kausapin ang doctor mo.", "Si baby, wala pang twelve weeks at may lagnat? Pedia agad.", "Ayaw dumede, o konti lang, nang mahigit eight hours? Pedia agad din.", "Hindi o hirap gisingin, o sobrang hina sumuso? Emergency agad, sabi ng AAP."]}
```

#### `sakrefs`: the sources: a headline, a checked tag, cards that drop in from above at their beats with a round milk-drop badge carrying the number; a chip at chipAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | MM/YYYY. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 22, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "sakrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "CDC", "sub": "Flu & breastfeeding", "at": "c1+0.5"}, {"name": "NHS", "sub": "Breastfeeding & meds", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, CDC, at NHS.", "Links nasa description."]}
```

#### `sakcard`: the closing teal card; under it mom (woman) holding the whole baby girl (bow) beside dad (man) with his arm around them, hearts float up. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "sakcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep239 components -->

<!-- ep236 components -->
#### `tngq`: the belief hook: a tag, the belief as a question; night with a moon and twinkling stars, a dad (man) feeds the whole baby girl (bow) lying flat on a mat with a bottle, Lola (a woman with a grey bun and glasses) beside them raises a finger that wags (idle); two empty ear-tag MYTH / FACT labels swing in at optsAt and sway (Dad Lessons, Myth or fact?)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22. |
| `ask` | Up to 28, `*teal*` markup. |
| `optsAt` | When the two labels swing in. |

```json
{"id": "hook", "type": "tngq", "tag": "SABI NG MATATANDA", "ask": "Dede nang *nakahiga?*", "optsAt": "c2", "captions": ["\"Huwag padedehin sa bote nang nakahiga,", "papasok ang gatas sa tenga!\"", "Sabi 'yan ni Lola. Myth or fact?"]}
```

#### `tngwhy`: why people say it: two panels at their beats (the whole baby girl lying flat with a bottle while a milk drop slides from her mouth toward a little ear, again and again; Lola (woman) passing the advice to mom (woman) under a speech bubble with an ear and a bottle that pulses); a note at noteAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | Exactly 2 of `{"text": up to 22, "at"}`. |
| `note` / `noteAt` | Up to 30. |

```json
{"id": "why", "type": "tngwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Tulo papuntang tenga", "at": "c1"}, {"text": "Bilin ng mga Lola", "at": "c2"}], "note": "Pero may basis ba?", "noteAt": "c2+1.4", "captions": ["Gets ko why sinasabi 'to ni Lola.", "'Pag nakahiga si baby, minsan tumutulo ang gatas papuntang tenga.", "Matagal na 'tong advice ng mga Lola. Pero may basis ba?"]}
```

#### `tngcheck`: what the sources say: the whole baby girl (bow) lying flat on a mat with a bottle, dashed lines to a round inset with a doodle ear and a little bendy straw where milk drops travel (idle loop from 0.8 s); labels outside with leader lines; rows with a source chip slide in at their beats; an empty verdict box at blankAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | 1-3 of `{"src": up to 12, "text": up to 30, "at"}`. |
| `blank` / `blankAt` | Up to 20. |

```json
{"id": "check", "type": "tngcheck", "title": "Sabi ng *research*", "rows": [{"src": "AAP", "text": "Gatas → eustachian tube", "at": "c0+0.8"}, {"src": "MedlinePlus", "text": "Mas madalas ang ear infection", "at": "c3"}], "blank": "Verdict: ?", "blankAt": "c4+1.6", "captions": ["Sabi ng AAP, 'pag dumedede sa bote nang nakahiga,", "pwedeng dumaloy ang gatas sa eustachian tube,", "ang tube na nagko-connect sa lalamunan at middle ear.", "Sabi naman ng MedlinePlus, mas madalas ang ear infection", "sa batang laging dumedede sa bote nang nakatihaya."]}
```

#### `tngrisk`: more risk: exactly two cards at their beats (`choke`: the baby girl lying flat with a bottle under a pulsing warning sign; `prop`: a bottle propped on a rolled blanket at the baby girl's mouth with nobody near, a red X pops in over it for 0.6 s from 0.4 s after the card), each with a source chip; a note at noteAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `items` | Exactly 2 of `{"icon", "text": up to 20, "src": up to 14, "at"}`. |
| `note` / `noteAt` | Up to 36. |

```json
{"id": "risk", "type": "tngrisk", "title": "May *isa pa*", "items": [{"icon": "choke", "text": "Pwedeng mabulunan", "src": "AAP", "at": "c0+0.8"}, {"icon": "prop", "text": "Naka-prop na bote", "src": "NHS", "at": "c1"}], "note": "Laging may kasama si baby", "noteAt": "c3", "captions": ["May isa pa. Sabi ng AAP, mas risky mabulunan kapag nakahiga.", "At ang bote na naka-prop habang mag-isa si baby?", "Pwede rin siyang mabulunan, sabi ng NHS.", "Kaya habang dumedede, laging may kasama si baby."]}
```

#### `tngstamp`: the verdict: two tags labelled MYTH and FACT hang from a laundry line on pegs and swing in turn every 0.5 s until stampAt, then drop away and a round stamp lands (green for FACT); a label at labelAt and a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 28, `*teal*` markup. |
| `verdict` | `MYTH` or `FACT`. |
| `stampAt` | When the stamp lands. |
| `label` / `labelAt` | Up to 40. |
| `src` | Up to 40. |

```json
{"id": "verdict", "type": "tngstamp", "ask": "Papasok ba sa *tenga?*", "verdict": "FACT", "stampAt": "c1", "label": "Sa bote: *semi-upright si baby*", "labelAt": "c3", "src": "AAP · MedlinePlus · NHS", "captions": ["So, totoo ba ang bilin ni Lola?", "Fact!", "Pwede ngang tumaas ang risk ng ear infection.", "Kaya sa bote, semi-upright si baby."]}
```

#### `tnghold`: how to do it: a dad (man) on a chair holds the baby girl (bow) semi-upright in the crook of his arm with the bottle tipped to her mouth, a dashed angle arc, little bubbles rise in the bottle (idle); rows slide in at their beats with moving icons (`semi`: a semi-upright baby, `tilt`: a tipped bottle, `noprop`: a propped bottle with a red X, `sleep`: a bottle left in a little bed under a moon with a red X); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `rows` | 1-4 of `{"icon", "text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "tnghold", "title": "Paano ang *tama?*", "rows": [{"icon": "semi", "text": "Semi-upright, ulo sa braso mo", "at": "c0+0.8"}, {"icon": "tilt", "text": "Laging may gatas ang nipple", "at": "c2"}, {"icon": "noprop", "text": "Huwag i-prop, huwag iwan", "at": "c4"}, {"icon": "sleep", "text": "Huwag iwan sa kama na may bote", "at": "c5"}], "src": "AAP · NHS", "captions": ["Ano ang tamang way? Semi-upright si baby,", "ang ulo niya nasa braso mo, sabi ng AAP at NHS.", "I-angle ang bote para laging may gatas ang nipple,", "para hindi siya nakakalunok ng hangin.", "Huwag i-prop ang bote, at huwag siyang iwan na may bote.", "Kahit sa kama, bawal ang bote kung walang kasama si baby, sabi ng NHS."]}
```

#### `tngtier`: when to get help: one to three cards with a coloured top band (`talk` teal, `now` amber, `er` red) and a mono label; rows with a round badge whose icon wiggles (`cry`, `fever`, `ear`, `worry`); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, `*teal*` markup. |
| `groups` | 1-3 of `{"label": up to 24, "tone", "at", "rows": 1-3 of {"icon", "text": up to 32, "at"}}`. |
| `src` | Up to 40. |

```json
{"id": "flags", "type": "tngtier", "title": "Kailan *magtatanong?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "cry", "text": "Iyak na hindi mapatahan", "at": "c0+0.3"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c3", "rows": [{"icon": "fever", "text": "Wala pang 6 months, may lagnat", "at": "c3+0.3"}, {"icon": "ear", "text": "Tulo sa tenga, maga sa likod", "at": "c4"}]}], "src": "MedlinePlus", "captions": ["Iyak nang iyak at hindi mapatahan? Kausapin si pedia.", "Sabi ng MedlinePlus, 'yan madalas ang main sign", "ng ear infection sa babies.", "Wala pang six months at may lagnat? Pedia agad.", "May tulo sa tenga, o maga sa likod nito? Pedia agad din."]}
```

#### `tngrefs`: the sources: a headline, a checked tag, cards that bounce down from above at their beats with a round ear badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | MM/YYYY. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 22, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "tngrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NIH MedlinePlus", "sub": "Ear infections", "at": "c1+0.5"}, {"name": "NHS", "sub": "Bottle feeding", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, MedlinePlus ng NIH, at NHS.", "Links nasa description."]}
```

#### `tngcard`: the closing teal card; under it a dad (man) feeding the baby girl (bow) semi-upright with a bottle beside a mom (woman), hearts float up from 1.2 s every 1.6 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "tngcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep236 components -->

<!-- ep250 components -->
#### `ngpq`: question hook: a tag, a big coral line, a line under it; the whole baby girl (bow) smiling with one little bottom tooth that sparkles, a baby toothbrush and a toothpaste tube with a "?" bob beside her; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `big` | Up to 12. |
| `ask` | Up to 26. |
| `chip` | Up to 30. |

```json
{"id": "hook", "type": "ngpq", "tag": "TANONG", "big": "Ngipin na!", "ask": "kailan *sisipilyuhin?*", "chip": "Toothpaste na ba?", "chipAt": "c1", "captions": ["Lumabas na ang unang ngipin ni baby!", "Kailan mo ba siya sisimulang i-toothbrush, at puwede na ba ang toothpaste?"]}
```

#### `ngppov`: the dad moment: a grocery aisle; the dad (man) holds a baby toothbrush under a bobbing thought bubble; Kyra (bow, no teeth yet) lies smiling in her pram, face clear; a name tag; a chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` | Up to 30. |
| `stop` | Up to 28. |

```json
{"id": "kyra", "type": "ngppov", "name": "Kyra", "chip": "Kailan ba magsisimula?", "chipAt": "c1", "stop": "Research muna", "stopAt": "c3", "captions": ["Si Kyra, wala pang ngipin.", "Pero sa grocery, napahinto ako sa mga baby toothbrush.", "Kailan ba talaga nagsisimula?", "Kaya nag-research ako."]}
```

#### `ngpgum`: before teeth: a round inset of the baby girl's (bow) gummy smile beside a folded soft cloth with water drops that wipes side to side; rows with icons (cloth, sun, moon) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | Between 1 and 3 entries. |
| `text` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "gums", "type": "ngpgum", "title": "Wala pang *ngipin?*", "rows": [{"icon": "cloth", "text": "Soft cloth sa gilagid", "at": "c0+0.6"}, {"icon": "sun", "text": "Umaga, after first feeding", "at": "c2"}, {"icon": "moon", "text": "Before bedtime", "at": "c2+1.8"}], "src": "CDC", "captions": ["Kahit wala pang ngipin, sabi ng CDC,", "punasan ang gilagid niya ng malinis at malambot na cloth.", "Twice a day: sa umaga after the first feeding, at before bedtime."]}
```

#### `ngpstart`: first tooth, start brushing: a pink gum where a little tooth rises up and sparkles, beside a big baby toothbrush (soft bristles, small head, thick handle); rows with icons (tooth, brush, handle) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | Between 1 and 3 entries. |
| `text` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "start", "type": "ngpstart", "title": "Unang ngipin? *Start na*", "rows": [{"icon": "tooth", "text": "Unang ngipin = toothbrush na", "at": "c0+0.6"}, {"icon": "brush", "text": "Soft bristles, small head", "at": "c3"}, {"icon": "handle", "text": "Makapal na handle", "at": "c3+1.5"}], "src": "AAP · NHS", "captions": ["Pagkalabas ng unang ngipin, start na ang toothbrush, sabi ng AAP at NHS.", "Kadalasan, around six months 'yan, pero puwedeng mas maaga o mas late.", "Gamitin ang toothbrush for babies:", "soft bristles, small head, at makapal na handle."]}
```

#### `ngpsmear`: toothpaste: an ask pill at askAt; a toothbrush head with a tiny smear and a magnifier that shows the smear next to one grain of rice; a size pill at sizeAt; an age pill at ageAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `ask` | Up to 34. |
| `size` | Up to 30. |
| `age` | Up to 26. |
| `src` | Up to 40. |

```json
{"id": "paste", "type": "ngpsmear", "title": "Gaano *karami?*", "ask": "Under 2? Tanungin si pedia/dentist", "askAt": "c0+0.3", "size": "Kasing-laki ng butil ng bigas", "sizeAt": "c3", "age": "Hanggang three years old", "ageAt": "c4", "src": "CDC · AAP", "captions": ["Toothpaste? Para sa under two years old,", "sabi ng CDC, tanungin muna si pedia o dentist.", "Kapag fluoride toothpaste ang gamit, smear lang,", "kasing-laki ng butil ng bigas,", "hanggang three years old, sabi ng AAP."]}
```

#### `ngpday`: twice a day: one or two time cards (sun, moon) flip in at their beats; under them the whole baby girl (bow) lies on a mat smiling while a small toothbrush wiggles beside her cheek; a tip pill at tipAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `slots` | Between 1 and 2 entries. |
| `text` | Up to 16. |
| `tip` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "routine", "type": "ngpday", "title": "Twice a *day*", "slots": [{"icon": "sun", "text": "After breakfast", "at": "c0+0.5"}, {"icon": "moon", "text": "Before bedtime", "at": "c0+1.8"}], "tip": "Mas madali kapag nakahiga", "tipAt": "c1", "src": "AAP", "captions": ["Brush twice a day: after breakfast at before bedtime, sabi ng AAP.", "Mas madali raw kapag nakahiga si baby habang sinisipilyo."]}
```

#### `ngpbote`: protect her teeth: rows with a drawn icon (bed: a bottle on a pillow; sweet: a bottle with a candy; dentist: a tooth on a calendar) and a mark (tone no: red X, ok: teal check) that stamps after the row lands; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `items` | Between 1 and 3 entries. |
| `text` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "protect", "type": "ngpbote", "title": "Protektahan ang *ngipin*", "items": [{"icon": "bed", "text": "Walang bote sa tulog o nap", "tone": "no", "at": "c0+0.5"}, {"icon": "sweet", "text": "Walang matamis sa bote", "tone": "no", "at": "c2"}, {"icon": "dentist", "text": "Dentist by first birthday", "tone": "ok", "at": "c3"}], "src": "AAP · CDC · NHS", "captions": ["Para protektado ang ngipin niya, sabi ng AAP:", {"say": "huwag siyang patulugin nang may bote, sa /ɡaˈbi/ man o sa nap.", "show": "huwag siyang patulugin nang may bote, sa gabi man o sa nap."}, "At huwag lagyan ng matamis na inumin ang bote niya.", "Unang dentist visit: by her first birthday, o within six months ng unang ngipin."]}
```

#### `ngptier`: red flags: one or two cards with a band (er red, now amber, talk teal) carrying a little tooth; rows with a round icon badge (white, brown, ask) that bobs; a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | Between 1 and 2 entries. |
| `label` | Up to 22. |
| `rows` | Between 1 and 4 entries. |
| `text` | Up to 30. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "ngptier", "title": "Ano'ng *bantayan?*", "groups": [{"label": "PEDIA O DENTIST", "tone": "talk", "at": "c0", "rows": [{"icon": "white", "text": "May white spots sa ngipin", "at": "c0+0.4"}, {"icon": "brown", "text": "Brown o black spots, o butas", "at": "c2"}]}], "src": "AAP", "captions": ["Kausapin si pedia o dentist kung may white spots sa ngipin niya.", "Sabi ng AAP, sign 'yan na nawawalan ng minerals ang ngipin.", "Pati kung may tan, brown o black spots, o may butas: sign 'yan ng tooth decay."]}
```

#### `ngprefs`: the sources: a headline, a checked tag, cards that slide in at their beats with a tooth badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `refs` | Between 1 and 4 entries. |
| `name` | Up to 18. |
| `sub` | Up to 20. |
| `chip` | Up to 28. |

```json
{"id": "sources", "type": "ngprefs", "headline": "Hindi hula. *Research* 'to.", "checked": "01/2027", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "CDC", "sub": "cdc.gov", "at": "c1+0.4"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, CDC, at NHS.", "Links nasa description."]}
```

#### `ngpcard`: the closing teal card; under it a bathroom: mom (a woman) and dad (a man) beside a little sink with a cup of toothbrushes; the whole baby girl (bow) smiles with her one tooth in a bassinet between them; hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | Between 1 and 3 entries. |
| `line` | Up to 52. |

```json
{"id": "pedia", "type": "ngpcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep250 components -->

<!-- ep255 components -->
#### `heleq`: question hook: a tag, a big coral line, a line under it; a night nursery with a moon window and the whole baby girl (bow) wide awake on her back in her crib, two bobbing "!" marks; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `big` | Up to 13. |
| `ask` | Up to 26. |
| `chip` | Up to 30. |

```json
{"id": "hook", "type": "heleq", "tag": "TANONG", "big": "Gising agad!", "ask": "pagkalapag sa *crib?*", "chip": "May paraan ba?", "chipAt": "c1", "captions": ["Tulog na sa braso mo, pero pagkalapag sa crib, gising agad?", "May paraan ba para mas madali ang bedtime?"]}
```

#### `helepov`: the dad moment: two night panels; the dad (man) sways Kyra (bow) asleep in a blanket on his forearm, face clear; at twoAt the same baby wide awake in her crib with bobbing "!" marks; a name tag; a chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` | Up to 30. |
| `stop` | Up to 28. |

```json
{"id": "kyra", "type": "helepov", "name": "Kyra", "twoAt": "c1", "chip": "Dilat agad!", "chipAt": "c1+1", "stop": "Research muna", "stopAt": "c2", "captions": [{"say": "Si Kyra, /ɡaˈbi ɡaˈbi/, sa braso ko lang nakakatulog.", "show": "Si Kyra, gabi-gabi, sa braso ko lang nakakatulog."}, "Pagkalapag ko sa crib, dilat agad ang mata niya.", "Kaya nag-research ako."]}
```

#### `helenorm`: why it's normal: a round inset with the baby girl (bow) asleep, a sleep line that draws itself, wobbly before a "4 mo" flag and even after; rows with icons (arms, wave) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 3 entries. |
| `text` | Up to 40. |
| `src` | Up to 40. |

```json
{"id": "normal", "type": "helenorm", "title": "Normal *'yan*", "rows": [{"icon": "arms", "text": "Early weeks: sa braso lang nakakatulog", "at": "c0+0.6"}, {"icon": "wave", "text": "Regular sleep cycles: mga 4 months", "at": "c2"}], "src": "NHS · AAP", "captions": ["Una, normal 'yan. Sabi ng NHS, lalo na sa early weeks,", "puwedeng sa braso lang ni Mommy o Daddy nakakatulog si baby.", "At sabi ng AAP, wala pang regular sleep cycles ang babies", "hanggang mga four months."]}
```

#### `helesteps`: routine steps: a zigzag path of numbered step cards with drawn icons (bath, pajama, story, dim, kiss) that pop in at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `steps` | 2 to 5 entries. |
| `text` | Up to 26. |
| `src` | Up to 40. |

```json
{"id": "steps", "type": "helesteps", "title": "Simpleng *routine*", "steps": [{"icon": "bath", "text": "Paligo", "at": "c2"}, {"icon": "pajama", "text": "Pajama at bagong diaper", "at": "c2+1"}, {"icon": "story", "text": "Kuwento o hele", "at": "c3"}, {"icon": "dim", "text": "Dim lights", "at": "c3+1"}, {"icon": "kiss", "text": "Kiss at yakap", "at": "c3+1.8"}], "src": "NHS", "captions": ["Pangalawa: isang simple at kalmadong bedtime routine.", "Sabi ng NHS, puwede itong makatulong para ma-settle siya.", "Halimbawa: paligo, pajama at bagong diaper,", "kuwento o hele, dim lights, tapos kiss at yakap."]}
```

#### `helesame`: same every night: three night cards with the same clock time and the same step dots, a timer ring that fills under a 30-45 min label; pills at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `items` | 1 to 3 entries. |
| `text` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "same", "type": "helesame", "title": "Pareho *gabi-gabi*", "items": [{"text": "Parehong oras ng tulog", "at": "c0+1"}, {"text": "Parehong pagkakasunod", "at": "c1"}, {"text": "Karaniwan, 30-45 minutes", "at": "c2"}], "src": "AAP · Cleveland Clinic", "captions": ["Ang susi, sabi ng AAP: regular na bedtime at predictable na steps.", {"say": "Parehong oras, parehong pagkakasunod-sunod, /ɡaˈbi ɡaˈbi/.", "show": "Parehong oras, parehong pagkakasunod-sunod, gabi-gabi."}, "Sabi ng Cleveland Clinic, karaniwan, mga thirty to forty-five minutes 'yan."]}
```

#### `heledrowsy`: drowsy, not asleep: a sleepy meter (gising, antok, tulog) with baby-girl face badges; the needle swings to antok over a crib with a bobbing arrow; the put-down pill at pillAt, the why pill at whyAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `pill` | Up to 36. |
| `why` | Up to 40. |
| `src` | Up to 40. |

```json
{"id": "drowsy", "type": "heledrowsy", "title": "Antok, *hindi tulog*", "pill": "4+ months: ilapag, antok pa", "pillAt": "c1", "why": "Tulong para matutong matulog on her own", "whyAt": "c3", "src": "AAP · 4+ months", "captions": ["Pangatlo, pag mga four months na siya:", "ilapag siya habang inaantok, hindi pa tulog.", "Sabi ng AAP, huwag nang hintaying makatulog siya.", "Nakakatulong daw ito para matuto siyang makatulog on her own,", "sa sarili niyang higaan."]}
```

#### `helesafe`: in the crib: a night crib with the whole baby girl (bow) asleep on her back and z's floating up; rows with a drawn icon (back, bottle, crib) and a mark (tone ok: teal check, no: red X); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `items` | 1 to 3 entries. |
| `text` | Up to 40. |
| `src` | Up to 40. |

```json
{"id": "safe", "type": "helesafe", "title": "Pagkalapag *sa crib*", "items": [{"icon": "back", "text": "Nakatihaya, every sleep, hanggang 1 year", "tone": "ok", "at": "c0+0.5"}, {"icon": "bottle", "text": "Walang bote sa higaan", "tone": "no", "at": "c1"}], "src": "AAP", "captions": ["Pagkalapag: nakatihaya, every sleep, hanggang one year old.", "At huwag siyang ilapag sa crib na may bote, sabi ng AAP."]}
```

#### `heletier`: red flags: one or two cards with a band (er red, now amber, talk teal) carrying a moon; rows with a round icon badge (crib, chat, worry) that bobs; a tip pill at tipAt with a small crib and a pulsing heart under it; a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1 to 2 entries. |
| `label` | Up to 22. |
| `rows` | 1 to 3 entries. |
| `text` | Up to 30. |
| `tip` | Up to 40. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "heletier", "title": "Kailan *magtatanong?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "crib", "text": "Hirap pa rin sa pagtulog", "at": "c0+0.6"}, {"icon": "chat", "text": "Kailangan ng routine advice", "at": "c0+1.8"}]}], "tip": "Iba-iba ang bawat baby", "tipAt": "c1+0.6", "src": "NHS", "captions": ["Kung hirap pa rin siya sa pagtulog, o kailangan mo ng routine advice,", "kausapin si pedia, sabi ng NHS."]}
```

#### `helerefs`: the sources: a headline, a checked tag, cards that slide in at their beats with a navy moon badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `refs` | 1 to 4 entries. |
| `name` | Up to 18. |
| `sub` | Up to 20. |
| `chip` | Up to 28. |

```json
{"id": "sources", "type": "helerefs", "headline": "Hindi hula. *Research* 'to.", "checked": "01/2027", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.4"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+0.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, at Cleveland Clinic.", "Links nasa description."]}
```

#### `helecard`: the closing teal card; under it a night nursery: mom (a woman) reads a book beside dad (a man) next to the crib where the whole baby girl (bow) sleeps on her back; a lamp glows, stars twinkle (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 entries. |
| `line` | Up to 52. |

```json
{"id": "pedia", "type": "helecard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep255 components -->

<!-- ep252 components -->
#### `subq`: question hook: a tag, a big coral line, a line under it; the whole baby girl (bow) sitting on a play mat with a toy block at her cheek, toys and a remote around her, a coin that glints and a "?" bubble; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `big` | Up to 12. |
| `ask` | Up to 26. |
| `chip` | Up to 30. |

```json
{"id": "hook", "type": "subq", "tag": "TANONG", "big": "Subo lahat!", "ask": "normal o *delikado?*", "chip": "Ano'ng bawal abutin?", "chipAt": "c1", "captions": ["Laruan, kamay, pati remote: lahat, isinusubo ni baby!", "Normal ba 'yan, o dapat na tayong kabahan?"]}
```

#### `subpov`: the dad moment: a living room; Kyra (bow) lies smiling on a play mat, fist near her mouth, face clear; a TV remote on the floor beside her with a pulsing glint; the dad (man) sits on the floor under a bobbing thought bubble; a name tag; a chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` | Up to 30. |
| `stop` | Up to 28. |

```json
{"id": "kyra", "type": "subpov", "name": "Kyra", "chip": "Paano kung maabot niya?", "chipAt": "c2", "stop": "Research muna", "stopAt": "c2+2", "captions": ["Si Kyra, one month old pa lang, pero sinusubo na niya ang kamao niya.", "Tapos napansin ko, nasa sahig ang remote, katabi niya.", "Paano kung maabot na niya 'yan? Kaya nag-research ako."]}
```

#### `subwhy`: why babies mouth things: a round inset of the baby girl's (bow) smiling face with a teether beside her cheek, and a marble that rolls to a narrow straw and stops; rows with icons (explore, airway) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 3 entries. |
| `text` | Up to 32. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "subwhy", "title": "Bakit *subo?*", "rows": [{"icon": "explore", "text": "Paraan niya ng pag-explore", "at": "c1"}, {"icon": "airway", "text": "Pero maliit pa ang airways niya", "at": "c2"}], "src": "CDC · AAP", "captions": ["Normal 'yan, sabi ng CDC at AAP:", "by six months, ganyan niya ine-explore ang mundo.", "Pero maliit pa ang airways niya,", "kaya puwedeng bumara doon ang maliit na bagay."]}
```

#### `subbawal`: keep away: a grid of tiles (coin, marble, ball, balloon, cap, button) that pop in at their beats, each with a label, and a red X that stamps on it; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `items` | 2 to 6 entries. |
| `text` | Up to 14. |
| `src` | Up to 40. |

```json
{"id": "bawal", "type": "subbawal", "title": "Ilayo kay *baby*", "items": [{"icon": "coin", "text": "Barya", "at": "c1"}, {"icon": "marble", "text": "Holen", "at": "c1+1.2"}, {"icon": "ball", "text": "Maliit na bola", "at": "c1+2.4"}, {"icon": "balloon", "text": "Balloons", "at": "c2"}, {"icon": "cap", "text": "Takip ng pen", "at": "c2+1.4"}, {"icon": "button", "text": "Butones", "at": "c3"}], "src": "AAP · NHS", "captions": ["Sabi ng AAP, ilayo sa abot niya ang mga puwede niyang ikabulunan:", "barya, holen o marbles, small balls,", "balloons, at takip ng ballpen.", "Dagdag ng NHS: pati butones."]}
```

#### `subrules`: house rules: rows with a drawn icon (label, sibling, sofa, magnet) and a mark (tone no: red X, ok: teal check) that stamps after the row lands; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `items` | 1 to 4 entries. |
| `text` | Up to 34. |
| `src` | Up to 40. |

```json
{"id": "rules", "type": "subrules", "title": "Bantay-*bahay*", "items": [{"icon": "label", "text": "Sundin ang age label ng toys", "tone": "ok", "at": "c0+0.5"}, {"icon": "sibling", "text": "Toys ni kuya at ate, ilayo", "tone": "no", "at": "c2"}, {"icon": "sofa", "text": "Silipin ilalim ng sofa at cushions", "tone": "ok", "at": "c3"}, {"icon": "magnet", "text": "Maliit na magnets, ilayo", "tone": "no", "at": "c5"}], "src": "AAP · NHS", "captions": ["Sundin ang age label ng laruan, sabi ng AAP:", "kasama sa basehan niyan ang choking risk.", "Ilayo ang toys ni kuya at ate, baka may maliliit na piyesa.", "Silipin ang ilalim ng furniture at ng cushions,", "baka may barya o battery.", "Sabi ng NHS, ilayo ang magnetic toys na may maliliit na piyesa:", "kapag nalunok, puwedeng magdikit-dikit ang magnets sa loob ng bituka."]}
```

#### `subbatt`: button batteries: a silver coin battery beside a clock whose hand sweeps round, with a clock pill; a strip of devices (remote, key, thermo, card, toy) with labels that pop in from devAt; a tape pill at tapeAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `clock` | Up to 24. |
| `devices` | 1 to 5 entries. |
| `text` | Up to 10. |
| `tape` | Up to 32. |
| `src` | Up to 40. |

```json
{"id": "battery", "type": "subbatt", "title": "Button *battery*", "devices": [{"icon": "remote", "text": "Remote"}, {"icon": "key", "text": "Car key"}, {"icon": "thermo", "text": "Thermo"}, {"icon": "toy", "text": "Toys"}, {"icon": "card", "text": "Card"}], "devAt": "c1", "clock": "Pinsala within 2 hours", "clockAt": "c2+1", "tape": "Sarado at naka-tape ang takip", "tapeAt": "c4", "src": "AAP · NHS", "captions": ["Extra delikado ang button battery: 'yung maliit, bilog at silver.", "Nasa remote 'yan, car key, thermometer, toys, at musical greeting cards.", "Kapag nalunok, puwede nitong sunugin ang esophagus,", "ang daanan ng pagkain, within two hours, sabi ng AAP.", "Kaya siguraduhing sarado ang battery cover, i-tape pa,", "at itago sa hindi niya abot."]}
```

#### `subtier`: red flags: one or two cards with a band (er red, now amber, talk teal) carrying a little coin battery; rows with a round icon badge (batt, air, blue, mute) that bobs; a tip pill at tipAt; a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1 to 2 entries. |
| `label` | Up to 22. |
| `rows` | 1 to 4 entries. |
| `text` | Up to 30. |
| `tip` | Up to 40. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "subtier", "title": "Kailan *emergency?*", "groups": [{"label": "EMERGENCY AGAD", "tone": "er", "at": "c0", "rows": [{"icon": "batt", "text": "Nakalunok ng button battery", "at": "c1"}, {"icon": "air", "text": "Hindi makahinga", "at": "c3"}, {"icon": "mute", "text": "Walang iyak o tunog", "at": "c3+1.4"}, {"icon": "blue", "text": "Nagiging asul ang kulay", "at": "c4"}]}], "tip": "Sabihin: baka battery. Huwag pasukahin.", "tipAt": "c2", "src": "AAP", "captions": ["Emergency agad, sabi ng AAP:", "nakalunok ng button battery? ER agad, o tumawag sa nine-one-one.", "Sa ER, sabihin na baka button battery 'yon, at huwag siyang pasukahin.", "At kapag hindi siya makahinga, walang iyak o tunog,", "o nagiging asul ang kulay niya, kailangan niya ng tulong agad."]}
```

#### `subrefs`: the sources: a headline, a checked tag, cards that slide in at their beats with a toy-block badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `refs` | 1 to 4 entries. |
| `name` | Up to 18. |
| `sub` | Up to 20. |
| `chip` | Up to 28. |

```json
{"id": "sources", "type": "subrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "01/2027", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "CDC", "sub": "cdc.gov", "at": "c1+0.4"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, CDC, at NHS.", "Links nasa description."]}
```

#### `subcard`: the closing teal card; under it a play corner: mom (a woman) and dad (a man) sit on a mat beside the whole baby girl (bow) lying smiling, under a high shelf with a lidded toy box; hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 entries. |
| `line` | Up to 52. |

```json
{"id": "pedia", "type": "subcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `blnq`: question hook: a tag, a big coral line, a line under it; the whole baby girl (bow) in a high chair gagging on her first spoonful (eyes squeezed, tongue forward, a tear) with loud sound arcs, a bowl and a "?" bubble; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `big` | Up to 12. |
| `ask` | Up to 26. |
| `chip` | Up to 30. |

```json
{"id": "hook", "type": "blnq", "tag": "TANONG", "big": "Naduwal!", "ask": "o *nabulunan?*", "chip": "Alin ang delikado?", "chipAt": "c1", "captions": ["First bite ni baby, biglang naduwal!", "Nabulunan na ba siya, o normal lang 'yan?"]}
```

#### `blnpov`: the dad moment: a handaan under banderitas; the dad (man) holds a small spoon under a bobbing thought bubble; Kyra (bow) lies smiling in her pram, face clear; a name tag; a chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` | Up to 30. |
| `stop` | Up to 28. |

```json
{"id": "kyra", "type": "blnpov", "name": "Kyra", "chip": "Paano malalaman?", "chipAt": "c2", "stop": "Research muna", "stopAt": "c3", "captions": ["Si Kyra, months away pa from solids.", "Pero at a family party, naisip ko:", "paano kung maduwal siya sa first bite niya? Dangerous na ba 'yon?", "Kaya nag-research ako."]}
```

#### `blnvs`: gag vs choke: two cards flip in at their beats, each with a band label (gag teal, choke red), the baby girl's face (gag: loud, with pulsing sound arcs; choke: quiet, bluish lips, a mute sign) and short lines at their beats; a tip pill at tipAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `slots` | Between 2 and 2 entries. |
| `label` | Up to 16. |
| `lines` | Between 1 and 3 entries. |
| `line` | Up to 16. |
| `tip` | Up to 32. |
| `src` | Up to 40. |

```json
{"id": "vs", "type": "blnvs", "title": "Gag o *choke?*", "slots": [{"icon": "gag", "label": "GAG: NORMAL", "at": "c0+0.4", "lines": [{"text": "Maingay", "at": "c2"}, {"text": "Namumula", "at": "c2+1"}, {"text": "Naluluha", "at": "c2+2"}]}, {"icon": "choke", "label": "CHOKE: DELIKADO", "at": "c3", "lines": [{"text": "Tahimik", "at": "c3+0.4"}, {"text": "Hirap huminga", "at": "c4"}, {"text": "Nagiging asul", "at": "c4+1.6"}]}], "tip": "Brown skin? Gilagid, labi, kuko", "tipAt": "c5", "src": "NHS", "captions": ["Sabi ng NHS, normal na reflex ang gagging, o pagduwal,", "habang nag-le-learn si baby to chew and swallow.", "Gagging is loud: puwedeng mamula ang face niya at maluha ang eyes.", "Choking is quiet.", "Hirap siyang huminga, at puwedeng mag-blue ang skin niya.", {"say": "Sa brown skin, tingnan ang gilagid, ang loob ng /ˈlabiʔ/, at ang kuko.", "show": "Sa brown skin, tingnan ang gilagid, ang loob ng labi, at ang kuko."}]}
```

#### `blnwhy`: why gagging helps: a round inset of the baby girl's (bow) smiling face beside a teal shield where a food blob bounces back; rows with icons (guard, slow, smooth) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | Between 1 and 3 entries. |
| `text` | Up to 32. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "blnwhy", "title": "Bakit may *gag?*", "rows": [{"icon": "guard", "text": "Bantay ng daanan ng hangin", "at": "c1"}, {"icon": "slow", "text": "Dahan-dahan, mas maliit na subo", "at": "c3"}, {"icon": "smooth", "text": "Mas smooth na pagkain", "at": "c3+1.6"}], "src": "Seattle Children's", "captions": ["Good reflex pa nga ang gagging, sabi ng Seattle Children's:", "pinipigilan nitong pumasok ang pagkain sa daanan ng hangin.", "Kapag naduduwal siya, dahan-dahan lang:", "mas maliit na subo, o mas smooth na pagkain."]}
```

#### `blnseat`: how to feed safely: rows with a drawn icon (chair, watch, car, walk) and a mark (tone no: red X, ok: teal check) that stamps after the row lands; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `items` | Between 1 and 4 entries. |
| `text` | Up to 32. |
| `src` | Up to 40. |

```json
{"id": "seat", "type": "blnseat", "title": "Iwas-*bulunan*", "items": [{"icon": "chair", "text": "Nakaupo nang tuwid, high chair", "tone": "ok", "at": "c0+0.5"}, {"icon": "watch", "text": "Laging bantayan habang kumakain", "tone": "ok", "at": "c1"}, {"icon": "car", "text": "Walang kain sa kotse o stroller", "tone": "no", "at": "c2"}, {"icon": "walk", "text": "Hindi habang lakad o nakahiga", "tone": "no", "at": "c3"}], "src": "NHS · CDC", "captions": ["Para iwas-bulunan, paupuin siya nang tuwid sa high chair, sabi ng NHS at CDC.", "Always bantayan siya habang kumakain.", "Huwag siyang pakainin sa kotse o sa stroller,", "o habang naglalakad o nakahiga."]}
```

#### `blncut`: cut and avoid: a grape that a knife splits into four quarters beside a quartered cherry tomato; the cut pill at cutAt; an avoid strip of crossed-out foods (nut, carrot, apple, popcorn) with labels at avoidAt; an avoid pill; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `cut` | Up to 32. |
| `avoid` | Between 1 and 4 entries. |
| `text` | Up to 11. |
| `avoidText` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "cut", "type": "blncut", "title": "Hiwain, *iwasan*", "cut": "Bilog at maliit? Hiwain into 4", "cutAt": "c1", "avoid": [{"icon": "nut", "text": "Nuts"}, {"icon": "carrot", "text": "Raw carrot"}, {"icon": "apple", "text": "Raw apple"}, {"icon": "popcorn", "text": "Popcorn"}], "avoidAt": "c2", "avoidText": "Iwasan ang matitigas", "src": "NHS · CDC · AAP", "captions": ["Small, round foods, tulad ng grapes at cherry tomatoes,", "hiwain into four, sabi ng NHS.", "Iwasan ang matitigas: nuts, buo man o chopped, raw na carrots at apples,", "at popcorn, sabi ng CDC at AAP."]}
```

#### `blnready`: be ready: a first-aid kit whose lid pops up beside a class certificate; rows with icons (class, ask) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | Between 1 and 3 entries. |
| `text` | Up to 34. |
| `src` | Up to 40. |

```json
{"id": "ready", "type": "blnready", "title": "Maging *handa*", "rows": [{"icon": "class", "text": "CPR at first aid class", "at": "c1"}, {"icon": "ask", "text": "Tanungin si pedia: ano'ng gagawin?", "at": "c2"}], "src": "AAP · CDC", "captions": ["Ngayon pa lang, be ready.", "Sabi ng AAP, mag-enroll sa certified CPR at first aid class.", "At sabi ng CDC, tanungin si pedia kung ano'ng gagawin kapag nabulunan siya."]}
```

#### `blntier`: red flags: one or two cards with a band (er red, now amber, talk teal) carrying a little spoon; rows with a round icon badge (air, mute, blue, limp) that bobs; a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | Between 1 and 2 entries. |
| `label` | Up to 22. |
| `rows` | Between 1 and 4 entries. |
| `text` | Up to 30. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "blntier", "title": "Kailan *emergency?*", "groups": [{"label": "EMERGENCY AGAD", "tone": "er", "at": "c0", "rows": [{"icon": "air", "text": "Hindi makahinga, habol-hininga", "at": "c1"}, {"icon": "mute", "text": "Walang iyak o tunog", "at": "c2"}, {"icon": "blue", "text": "Nagiging asul ang kulay", "at": "c3"}, {"icon": "limp", "text": "Nanlalambot o walang malay", "at": "c3+1.8"}]}], "src": "AAP", "captions": ["Emergency agad, sabi ng AAP,", "kung hindi siya makahinga o habol ang hininga,", "kung hindi siya makaiyak o makagawa ng tunog,", "kung nagiging asul ang kulay niya, o nanlalambot o nawalan ng malay."]}
```

#### `blnrefs`: the sources: a headline, a checked tag, cards that slide in at their beats with a spoon badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `refs` | Between 1 and 4 entries. |
| `name` | Up to 18. |
| `sub` | Up to 20. |
| `chip` | Up to 28. |

```json
{"id": "sources", "type": "blnrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "01/2027", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "CDC", "sub": "cdc.gov", "at": "c1+0.4"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.8"}, {"name": "Seattle Children's", "sub": "seattlechildrens.org", "at": "c1+1.2"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, CDC, NHS, at Seattle Children's.", "Links nasa description."]}
```

#### `blncard`: the closing teal card; under it a room: mom (a woman) and dad (a man) beside the bassinet where the whole baby girl (bow) lies smiling, under a shelf with a bowl, a spoon and a little first-aid kit; hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | Between 1 and 3 entries. |
| `line` | Up to 52. |

```json
{"id": "pedia", "type": "blncard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep252 components -->

<!-- ep249 components -->
#### `duaq`: question hook: a tag, a big coral line, a line under it; a cloth duyan swings from a ceiling spring with the whole baby girl (bow) asleep in it, z's float up; an infant car seat with her asleep on the floor; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `big` | Up to 10. |
| `ask` | Up to 26. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "duaq", "tag": "TANONG", "big": "Zzz...", "ask": "sa *duyan* o car seat", "chip": "Ilipat o hayaan na?", "chipAt": "c1", "captions": ["Nakatulog si baby sa duyan, sa swing, o sa car seat.", "Ililipat mo ba siya, o hayaan na lang para hindi magising?"]}
```

#### `duapov`: the dad moment: a living room; Lola (a woman, grey bun) points at Kyra (bow) asleep in her car seat on the floor; the worried dad (man) holds the car keys under a bobbing thought bubble; a name tag under the car seat; Lola's chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 32. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "duapov", "name": "Kyra", "chip": "\"Hayaan mo na, baka magising\"", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": ["Pauwi kami galing check-up, nakatulog si Kyra sa car seat niya.", {"say": "Sabi ni Lola: \"Hayaan mo na diyan, /baˈka/ magising pa.\"", "show": "Sabi ni Lola: \"Hayaan mo na diyan, baka magising pa.\""}, "Gusto ko rin sana. Pero safe ba talaga? Kaya nag-research ako."]}
```

#### `duawhy`: why it's risky: a round inset where the baby girl's (bow) head droops forward in a reclined seat from 0.4 s to 1.4 s, beside a straw that kinks (an everyday picture of a squeezed airway); rows (`slump`, `chin`, `neck`) slide in at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 3 of `{"icon", "text", "at"}`, text up to 30. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "duawhy", "title": "Bakit *delikado?*", "rows": [{"icon": "slump", "text": "Bumabagsak ang ulo niya", "at": "c0+0.6"}, {"icon": "chin", "text": "Chin sa dibdib, baka ma-block", "at": "c2"}, {"icon": "neck", "text": "Wala pang control sa leeg", "at": "c3"}], "src": "AAP · NIH Safe to Sleep", "captions": ["Bakit? Sabi ng AAP, sa upright o inclined na gear,", "puwedeng bumagsak ang ulo niya paharap o patagilid.", "Kapag nakadikit ang chin niya sa dibdib, puwedeng ma-block ang airway niya.", "Lalo na sa young baby na wala pang control sa ulo at leeg, sabi ng NIH."]}
```

#### `duaflat`: the sleep surface: one to three cards (`flat` gets a teal check; `duyan` and `tilt` get a red X that stamps) pop in at their beats; a note pill at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 28. |
| `spots` | 1 to 3 of `{"icon", "text", "at"}`, text up to 18. |
| `note` / `noteAt` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "flat", "type": "duaflat", "title": "Flat, parang *mesa*", "spots": [{"icon": "flat", "text": "Flat at firm", "at": "c0+0.6"}, {"icon": "duyan", "text": "Duyan", "at": "c0+1.6"}, {"icon": "tilt", "text": "Naka-incline", "at": "c1"}], "note": "Fitted sheet lang, nakatihaya", "noteAt": "c2", "src": "NIH Safe to Sleep · AAP", "captions": ["Kaya ang rule ng NIH: flat ang higaan, parang mesa, hindi parang duyan.", "Kapag naka-incline nang more than ten degrees, hindi na safe, sabi ng AAP.", "Firm na mattress, fitted sheet lang, at laging nakatihaya siya."]}
```

#### `duanot`: not for sleep: a 2x2 grid of empty gear cards (`swing`, `bouncer`, `carseat`, `sling`) pop in at their beats, each with a crossed-moon badge; a note pill at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `items` | 1 to 4 of `{"icon", "text", "at"}`, text up to 16. |
| `note` / `noteAt` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "gear", "type": "duanot", "title": "Hindi *pantulog*", "items": [{"icon": "swing", "text": "Swing", "at": "c0+0.5"}, {"icon": "bouncer", "text": "Bouncer", "at": "c0+1.1"}, {"icon": "carseat", "text": "Car seat", "at": "c0+1.7"}, {"icon": "sling", "text": "Sling o carrier", "at": "c0+2.3"}], "note": "Okay gamitin, hindi higaan", "noteAt": "c1", "src": "AAP · NIH Safe to Sleep", "captions": ["Ang swing, bouncer, car seat at sling, okay gamitin ayon sa instructions nila.", "Pero hindi sila higaan sa pagtulog, kahit pang-nap lang."]}
```

#### `duamove`: what to do: an empty car seat on the floor, a dotted path draws itself from 0.4 s to 1.4 s over to the crib where the baby girl (bow) sleeps on her back; rows (`car`, `crib`, `swing`, `sling`) slide in at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 4 of `{"icon", "text", "at"}`, text up to 34. |
| `src` | Up to 40. |

```json
{"id": "move", "type": "duamove", "title": "Ano'ng *gawin?*", "rows": [{"icon": "car", "text": "Umaandar ang kotse? Okay lang", "at": "c0+0.6"}, {"icon": "crib", "text": "Pagdating, ilipat sa crib", "at": "c1"}, {"icon": "swing", "text": "Duyan, swing o sling? Ilipat din", "at": "c2"}, {"icon": "sling", "text": "Sa sling: kita ang mukha", "at": "c3"}], "src": "AAP · NIH · NHS", "captions": ["Habang umaandar ang kotse, okay lang na makatulog siya sa car seat.", "Pero pagdating, ilipat siya agad sa crib, nakatihaya.", "Nakatulog sa duyan, swing, bouncer o sling? Ilipat din siya as soon as possible.", "Habang naka-sling siya, dapat kita ang mukha niya,", "at hindi nakadikit ang chin sa dibdib."]}
```

#### `duatier`: red flags: one or two cards with a band (`er` red, `now` amber, `talk` teal) carrying a little moon; rows with a round icon badge (`breath`, `lips`, `wake`, `ask`) that bobs; a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1 or 2 of `{"label", "tone", "at", "rows"}`, label up to 22, 1 to 4 rows, text up to 30. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "duatier", "title": "Ano'ng *bantayan?*", "groups": [{"label": "EMERGENCY AGAD", "tone": "er", "at": "c0", "rows": [{"icon": "breath", "text": "Hirap huminga o may grunting", "at": "c0+0.4"}, {"icon": "lips", "text": "Asul, gray o maputla ang labi", "at": "c2"}, {"icon": "wake", "text": "Mahirap gisingin", "at": "c2+1.6"}]}, {"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c3", "rows": [{"icon": "ask", "text": "May tanong sa tulog niya", "at": "c3+0.4"}]}], "src": "NHS · AAP", "captions": ["Emergency agad kung hirap siyang huminga,", "o may grunting sound habang humihinga.", {"say": "Kung asul, gray o maputla ang /ˈlabiʔ/ niya, o mahirap siyang gisingin.", "show": "Kung asul, gray o maputla ang labi niya, o mahirap siyang gisingin."}, "May tanong tungkol sa tulog niya? Kausapin si pedia."]}
```

#### `duarefs`: the sources: a headline, a checked tag, cards that slide in at their beats with a moon badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | The month checked, like `12/2026`. |
| `refs` | 1 to 4 of `{"name", "sub", "at"}`, name up to 18, sub up to 20. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "duarefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NIH Safe to Sleep", "sub": "nichd.nih.gov", "at": "c1+0.4"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NIH Safe to Sleep, at NHS.", "Links nasa description."]}
```

#### `duacard`: the closing teal card; under it a night nursery: mom (a woman) and dad (a man) stand behind the crib where the baby girl (bow) sleeps on her back; hearts float up from 1.2 s, every 1.6 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 of `{"text", "at"}`, up to 52, *amber* markup. |

```json
{"id": "pedia", "type": "duacard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep249 components -->

<!-- ep247 components -->
#### `hlgq`: POV hook: a tag, a big coral line, a line under it; the whole baby girl (bow) lies near the edge of a big bed, her legs kick and a dotted arrow wobbles toward the edge; the wipes sit on a far shelf; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `big` | Up to 10. |
| `ask` | Up to 26. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "hlgq", "tag": "POV", "big": "1 segundo", "ask": "lang akong *tumalikod*", "chip": "Safe ba? Dad research", "chipAt": "c1", "captions": ["POV: kukunin mo lang ang wipes. Isang segundo lang.", "Nasa kama si baby, mag-isa. Safe ba talaga 'yon?"]}
```

#### `hlgpov`: the dad moment: a bedroom, the whole baby girl (bow) lies on the bed; the worried dad (man) reaches for the wipes on a high shelf under a bobbing thought bubble; a name tag; his chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 32. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "hlgpov", "name": "Kyra", "chip": "\"Di pa naman siya gumugulong\"", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": ["Si Kyra, nasa kama namin. Hindi pa siya marunong gumulong.", "Sabi ko sa sarili ko: \"Saglit lang naman, okay lang 'yan.\"", "Pero totoo ba 'yon? Kaya nag-research ako."]}
```

#### `hlgwhy`: why it's risky: a round inset with the whole baby girl (bow) kicking on a mattress near its edge, a dotted arrow draws itself from 0.4 s to 1.4 s; rows (`kick`, `roll`, `head`, `skull`) slide in at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 4 items, text up to 28. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "hlgwhy", "title": "Bakit *delikado?*", "rows": [{"icon": "kick", "text": "Malikot at sumisipa", "at": "c0+0.8"}, {"icon": "roll", "text": "Malapit na siyang gumulong", "at": "c1"}, {"icon": "head", "text": "Malaki ang ulo, nauuna", "at": "c2"}, {"icon": "skull", "text": "Malambot pa ang bungo", "at": "c3"}], "src": "NHS · AAP", "captions": ["Bakit delikado? Ayon sa NHS, mabilis mag-learn si baby na gumalaw-galaw at sumipa.", "At soon, gugulong na siya, kaya puwede siyang mahulog.", "Sabi ng AAP, malaki ang ulo niya kumpara sa katawan, kaya ulo ang madalas mauna.", "At soft at manipis pa ang bungo niya."]}
```

#### `hlgnever`: never leave her alone: spot cards (`bed`, `sofa`, `table`) with the baby girl on each pop in at their beats and a red X stamps on each corner 0.3 s later; a note pill at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 28. |
| `spots` | 1 to 3 items, text up to 16. |
| `note` / `noteAt` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "never", "type": "hlgnever", "title": "Never iwan, *kahit saglit*", "spots": [{"icon": "bed", "text": "Kama", "at": "c1"}, {"icon": "sofa", "text": "Sofa", "at": "c1+0.9"}, {"icon": "table", "text": "Changing table", "at": "c1+1.8"}], "note": "Kahit naka-strap pa siya", "noteAt": "c2", "src": "NHS · AAP · MedlinePlus", "captions": ["Kaya ang rule: never siyang iwan mag-isa,", "sa kama, sa sofa, o sa changing table, kahit isang segundo.", "Kahit naka-strap pa siya, hindi 'yon sapat, sabi ng AAP."]}
```

#### `hlgdo`: what to do: the whole baby girl (bow) on a changing mat on the floor, the dad's hand on her tummy (clear of her head), a basket of diapers within reach, a bouncer on the floor; rows (`floor`, `hand`, `reach`, `bouncer`) slide in at their beats and light the matching part; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 4 items, text up to 30. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "hlgdo", "title": "Ano'ng *gawin?*", "rows": [{"icon": "floor", "text": "Magpalit sa mat sa sahig", "at": "c0+0.6"}, {"icon": "hand", "text": "Laging may kamay sa kanya", "at": "c1"}, {"icon": "reach", "text": "Gamit, abot-kamay mo", "at": "c2"}, {"icon": "bouncer", "text": "Bouncer at car seat, sa sahig", "at": "c3"}], "src": "NHS · AAP", "captions": ["Mas safe: magpalit ng diaper sa changing mat na nasa sahig.", "Kapag nasa mataas siya, laging may isang kamay ka sa kanya.", "I-prepare ang diaper at wipes na abot-kamay mo, para hindi ka aalis.", "At ang bouncer o car seat, sa sahig ilagay, hindi sa mesa."]}
```

#### `hlgafter`: if she falls: the baby girl (bow) asleep in her crib, the dad (man) sitting beside it, a 24-hour clock whose hand ticks forward once a second from 0.6 s; rows (`phone`, `watch`, `sleep`) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 3 items, text up to 34. |
| `src` | Up to 40. |

```json
{"id": "after", "type": "hlgafter", "title": "Kung *nahulog* siya", "rows": [{"icon": "phone", "text": "Higit sa light bump? Call si pedia", "at": "c0+0.6"}, {"icon": "watch", "text": "May adult sa tabi, 24 hours", "at": "c1"}, {"icon": "sleep", "text": "Puwede siyang matulog", "at": "c2"}], "src": "AAP · NHS", "captions": ["Kung nahulog siya at higit sa light bump, tawagan agad si pedia.", "Dapat may adult sa tabi niya sa unang twenty-four hours.", "Puwede siyang matulog. No need gisingin, maliban kung sabi ni pedia."]}
```

#### `hlgtier`: what to watch: one or two cards with a band (`er` red, `now` amber, `talk` teal) carrying a little pillow; rows with a round icon badge (`faint`, `drowsy`, `cry`, `bump`, `vomit`) that bobs; a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1 to 2 items, 1 to 5 rows each, text up to 30. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "hlgtier", "title": "Ano'ng *bantayan?*", "groups": [{"label": "EMERGENCY AGAD", "tone": "er", "at": "c0", "rows": [{"icon": "faint", "text": "Nawalan ng malay o nangisay", "at": "c0+0.4"}, {"icon": "drowsy", "text": "Antok na antok, di magising", "at": "c1"}, {"icon": "vomit", "text": "Paulit-ulit na nagsusuka", "at": "c1+1.8"}, {"icon": "cry", "text": "Di mapatahan, ayaw dumede", "at": "c2"}, {"icon": "bump", "text": "Under one + bukol sa ulo", "at": "c3"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c4", "rows": [{"icon": "vomit", "text": "Isang suka lang, o worried ka", "at": "c4+0.4"}]}], "src": "AAP · NHS · MedlinePlus", "captions": ["Emergency agad kung nawalan siya ng malay, kahit saglit, o nangisay.", "Kung antok na antok siya, hindi magising, o paulit-ulit na nagsusuka.", "Kung iyak nang iyak, ayaw dumede, o iba ang kilos niya.", {"say": "Under one year at may bukol, /paˈsaʔ/ o sugat sa ulo? Emergency din, sabi ng NHS.", "show": "Under one year at may bukol, pasa o sugat sa ulo? Emergency din, sabi ng NHS."}, "Kung isang beses lang siyang nagsuka, o worried ka lang, tawagan agad si pedia."]}
```

#### `hlgrefs`: the sources: a headline, a checked tag, cards slide in at their beats with a pillow badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | See example. |
| `refs` | 1 to 4 items, text up to 18. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "hlgrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.4"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+0.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS at MedlinePlus.", "Links nasa description."]}
```

#### `hlgcard`: the closing teal card; under it mom (a woman) and dad (a man) sit on a play mat on the floor with the baby girl (bow) lying between them; hearts float up from 1.2 s, every 1.6 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 items, text up to 52. |

```json
{"id": "pedia", "type": "hlgcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep247 components -->

<!-- ep246 components -->
#### `kstq`: question hook: a tag, a big coral word, a line under it; a side-view taxi drives in place with a rear-facing carrier (the baby girl, bow, asleep) in the back window; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `big` | Up to 9. |
| `ask` | Up to 26. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "kstq", "tag": "CAR SEAT", "big": "Kandong?", "ask": "sa taxi o Grab, *okay ba?*", "chip": "AAP: never sa braso ng adult", "chipAt": "c1", "captions": ["Kandong lang si baby sa taxi o Grab. Okay lang ba?", "Sabi ng AAP: never dapat sumakay si baby sa braso ng adult."]}
```

#### `kstpov`: the dad moment: inside a taxi, street lights slide past the window; the worried dad (man) holds the whole baby girl (bow) on his lap, lola (a woman, gray bun, glasses) points; a name tag; lola's chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 30. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "kstpov", "name": "Kyra", "chip": "Lola: \"Kandong mo na lang!\"", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": ["Pauwi kami ni Kyra galing checkup, taxi lang ang nakuha namin.", "Sabi ni Lola: \"Kandong mo na lang, malapit lang naman.\"", "Pero safe ba talaga? Kaya nag-research ako."]}
```

#### `kstarms`: why not on a lap: an adult-arms panel (an X stamps at noAt) beside a rear-facing car seat panel (a check pops at yesAt); a shield and a stat that counts up for 0.9 s from statAt; a note at statNoteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `no` / `noAt` | Up to 18. |
| `yes` / `yesAt` | Up to 18. |
| `stat` / `statAt` | Up to 8. |
| `statNote` / `statNoteAt` | Up to 28. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "kstarms", "title": "Bakit hindi *kandong?*", "no": "Braso ng adult", "noAt": "c0+0.5", "yes": "Car seat", "yesAt": "c1", "stat": "71-82%", "statAt": "c2", "statNote": "mas mababang injury risk", "statNoteAt": "c3", "src": "AAP · CDC (vs seat belt lang)", "captions": ["Bakit hindi puwede ang kandong?", "Ayon sa AAP, ang car seat ang pumipigil sa injury, basta tama ang gamit.", "Sabi ng CDC, binabawasan nito ang injury risk sa crash", "ng seventy-one to eighty-two percent, kumpara sa seat belt lang."]}
```

#### `kstrear`: where and how: a top-down car with the rear-facing seat in the middle of the back row; rows (`rear`, `limit`, `back`, `airbag`) slide in at their beats and each lights its spot on the car (arrow, MAX tag, back row, crossed-out airbag); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 4 items, text up to 32. |
| `src` | Up to 40. |

```json
{"id": "where", "type": "kstrear", "title": "Saan at *paano?*", "rows": [{"icon": "rear", "text": "Rear-facing, nakaharap sa likod", "at": "c0+0.8"}, {"icon": "limit", "text": "Hanggang sa limit ng car seat", "at": "c1"}, {"icon": "back", "text": "Back seat, gitna kung puwede", "at": "c2"}, {"icon": "airbag", "text": "Never sa harap ng airbag", "at": "c3"}], "src": "AAP · CDC · NHS", "captions": ["Saan at paano? Rear-facing, nakaharap sa likod, mula sa unang uwi.", "Rear-facing hangga't kasya pa siya sa limit ng car seat niya.", "Ilagay sa back seat, at sa gitna kung puwede.", "At never sa front seat na may airbag. Puwede itong makasakit sa bata."]}
```

#### `kstfit`: fit check: a front close-up of the whole baby girl (bow) buckled in her seat, two fingers pinch the strap; checklist cards (`pinch`, `clip`, `thin`, `pad`) pop in at their beats and light the matching part; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 28. |
| `rows` | 1 to 4 items, text up to 26. |
| `src` | Up to 40. |

```json
{"id": "fit", "type": "kstfit", "title": "Fit check, *bago umandar*", "rows": [{"icon": "pinch", "text": "Pinch test sa strap", "at": "c1"}, {"icon": "clip", "text": "Chest clip, sa kili-kili", "at": "c2"}, {"icon": "thin", "text": "Manipis na damit lang", "at": "c3"}, {"icon": "pad", "text": "Walang dagdag na padding", "at": "c4"}], "src": "AAP HealthyChildren.org", "captions": ["Bago umandar, gawin ang fit check.", "Pinch test: sa balikat, wala kang dapat maipit na luwag sa strap.", "Ang chest clip, nasa gitna ng dibdib, kapantay ng kili-kili niya.", "Walang makapal na damit sa ilalim ng strap.", "At walang dagdag na padding na hindi kasama ng car seat."]}
```

#### `kstride`: on the road: a dotted road draws itself from 0.3 s to 1.5 s from a hospital to a house with a crib, a taxi with the sleeping baby girl drives along it; rows (`nap`, `adult`, `clock`, `crib`, `alone`) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 5 items, text up to 30. |
| `src` | Up to 40. |

```json
{"id": "ride", "type": "kstride", "title": "Sa *biyahe*", "rows": [{"icon": "nap", "text": "Tulog habang umaandar: okay", "at": "c0+0.6"}, {"icon": "adult", "text": "May adult sa tabi niya", "at": "c1"}, {"icon": "clock", "text": "Break kada two hours", "at": "c2"}, {"icon": "crib", "text": "Pagdating, sa crib o bassinet", "at": "c3"}, {"icon": "alone", "text": "Never mag-isa sa kotse", "at": "c4"}], "src": "AAP HealthyChildren.org", "captions": ["Puwede siyang makatulog sa biyahe, basta tama ang install.", "Mas okay kung may adult sa tabi niya sa back seat.", "Sa mahabang biyahe, mag-break about every two hours.", "Pagdating, ilipat sa crib o bassinet. Hindi safe matulog sa car seat doon.", "At never siyang iwan mag-isa sa kotse, kahit isang minuto."]}
```

#### `ksttier`: what to watch: one to three cards with a band (`now` amber, `stop` red, `talk` teal) carrying a little car seat; rows with a round icon badge (`slump`, `used`, `crash`, `preemie`) that bobs; a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1 to 3 items, text up to 34. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "ksttier", "title": "Ano'ng *bantayan?*", "groups": [{"label": "AYUSIN AGAD", "tone": "now", "at": "c1", "rows": [{"icon": "slump", "text": "Ulo sa dibdib? Ayusin ang anggulo", "at": "c1+0.4"}]}, {"label": "HUWAG GAMITIN", "tone": "stop", "at": "c3", "rows": [{"icon": "used", "text": "Second-hand, di alam ang history", "at": "c3+0.4"}, {"icon": "crash", "text": "Galing na sa crash", "at": "c3+2"}]}, {"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c4", "rows": [{"icon": "preemie", "text": "Preemie? Car seat check muna", "at": "c4+0.4"}]}], "src": "AAP · NHS", "captions": ["Ano'ng dapat bantayan?", "Nakayuko ang ulo hanggang dibdib? Puwedeng mabara ang hinga.", "Ayusin ang anggulo ng car seat, ayon sa instructions nito.", "Huwag gumamit ng second-hand na di alam ang history, o galing sa crash.", "Preemie si baby? Kausapin si pedia tungkol sa car seat check bago umuwi."]}
```

#### `kstrefs`: the sources: a headline, a checked tag, cards slide in at their beats with a steering-wheel badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | See example. |
| `refs` | 1 to 4 items, text up to 18. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "kstrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "CDC", "sub": "cdc.gov", "at": "c1+0.4"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, CDC at NHS.", "Links nasa description."]}
```

#### `kstcard`: the closing teal card; under it a parked taxi, mom (a woman) and dad (a man) walking home, the dad carrying the baby girl (bow) in her carrier; hearts float up from 1.2 s, every 1.6 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 items, text up to 52. |

```json
{"id": "pedia", "type": "kstcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep246 components -->

<!-- ep244 components -->
#### `dprq`: bold-number hook: a tag, a big number, a line under it; the whole baby girl (bow) lying on a changing mat, two pink patches on her diaper glow, her legs kick; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `big` | Up to 8, the big coral number. |
| `ask` | Up to 26, `*teal*` markup. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "dprq", "tag": "DIAPER RASH", "big": "1 sa 2", "ask": "baby ang *nagkaka-rash*", "chip": "AAP: at least half ng babies", "chipAt": "c1", "captions": ["At least half ng mga baby, magkaka-diaper rash at some point.", "Common 'yan, sabi ng AAP. Pero may tamang alaga."]}
```

#### `dprpov`: the dad moment at night: a moon window; the worried dad (man) at the changing table where the whole baby girl (bow) lies, lola (a woman, gray bun, glasses) tips a powder bottle that puffs from 0.9 s, every 1.4 s; a name tag; lola's chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 30. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "dprpov", "name": "Kyra", "chip": "Lola: \"Pulbuhan mo lang!\"", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": ["Two AM, nagpapalit ka ng diaper ni Kyra, at namumula ang pwet niya.", "Sabi ni Lola: \"Pulbuhan mo lang 'yan!\"", "Tama ba? Kaya nag-research ako."]}
```

#### `dprwhy`: why: a big diaper; at each row's beat a round cause badge (`wet`, `rub`, `wipe`, `soap`) pops beside it and the diaper's patches deepen; rows with the same icon; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `rows` | 1 to 4, each `{"icon", "text", "at"}`, text up to 32. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "dprwhy", "title": "Bakit *namumula?*", "rows": [{"icon": "wet", "text": "Ihi at pupu, matagal sa balat", "at": "c1"}, {"icon": "rub", "text": "Kiskis ng masikip na diaper", "at": "c2"}, {"icon": "wipe", "text": "Mabangong wipes o may alcohol", "at": "c3"}, {"icon": "soap", "text": "Sabon at bubble bath", "at": "c3+1.2"}], "src": "AAP · NHS · MedlinePlus", "captions": ["Bakit nga ba namumula?", "Kadalasan, matagal na nakadikit ang ihi at pupu sa balat niya.", "Puwede ring dahil sa kiskis ng diaper na masikip.", "O sa wipes na mabango o may alcohol, at sa sabon o bubble bath."]}
```

#### `dprsteps`: what to do: the whole baby girl (bow) on a towel with a breeze; a rail draws itself down from 0.3 s to 1.5 s behind numbered coral dots; each step card slides in at its beat; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `rows` | 1 to 5, each `{"text", "at"}`, text up to 32. |
| `src` | Up to 40. |

```json
{"id": "steps", "type": "dprsteps", "title": "Limang *gagawin*", "rows": [{"text": "Palitan agad ang diaper", "at": "c0+0.6"}, {"text": "Tubig at malambot na tela", "at": "c1"}, {"text": "Huwag kuskusin, dampian lang", "at": "c2"}, {"text": "Diaper-free time sa towel", "at": "c3"}, {"text": "Maluwag na diaper, lalo sa gabi", "at": "c4"}], "src": "AAP · NHS · MedlinePlus", "captions": ["Ano ang gagawin? Una, palitan agad ang diaper na may ihi o pupu.", "Linisin sa tubig at malambot na tela, o fragrance-free, alcohol-free wipes.", "Huwag kuskusin. Dampi-dampian lang, saka hayaang matuyo.", "Bigyan siya ng diaper-free time: ihiga sa towel nang walang diaper.", {"say": "At siguraduhing maluwag ang diaper, lalo na sa /ɡaˈbi/.", "show": "At siguraduhing maluwag ang diaper, lalo na sa gabi."}]}
```

#### `dprskip`: what to skip: product cards (`talc`, `soap`, `cover`, `tight`) in a 2x2 grid; each drops in at its beat and a red X stamps on it; a note chip at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `rows` | 1 to 4, each `{"icon", "text", "at"}`, text up to 24. |
| `note` / `noteAt` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "skip", "type": "dprskip", "title": "Iwasan *muna*", "rows": [{"icon": "talc", "text": "Pulbo o talc", "at": "c1"}, {"icon": "soap", "text": "Sabon, baby lotion", "at": "c2"}, {"icon": "cover", "text": "Plastic cover sa diaper", "at": "c3"}, {"icon": "tight", "text": "Masikip na diaper", "at": "c3+1.4"}], "note": "Puwedeng malanghap ang talc", "noteAt": "c1+1.6", "src": "MedlinePlus · NHS", "captions": ["Ano naman ang iwasan muna?", "Ang pulbo o talc. Sabi ng MedlinePlus, puwede itong malanghap ni baby.", "Sabon, baby lotion at bubble bath, puwedeng maka-irritate, sabi ng NHS.", "Iwasan din ang plastic cover sa ibabaw ng diaper, at ang masikip na diaper."]}
```

#### `dprtier`: when to see the pedia: one to three cards with a band (`talk` teal, `now` amber, `er` red) carrying a little diaper, rows with a round icon badge that bobs (`fever`, `hurt`, `days`, `spread`, `newborn`); a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1 to 3, each `{"label", "tone", "at", "rows"}`, label up to 22, 1 to 3 rows `{"icon", "text", "at"}` with text up to 34. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "dprtier", "title": "Kailan kay *pedia?*", "groups": [{"label": "PEDIA AGAD", "tone": "now", "at": "c1", "rows": [{"icon": "fever", "text": "May lagnat din", "at": "c1+0.4"}, {"icon": "hurt", "text": "Mukhang sobrang sakit", "at": "c1+1.6"}]}, {"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c2", "rows": [{"icon": "days", "text": "2-3 days, lumalala o di gumaganda", "at": "c2+0.4"}, {"icon": "spread", "text": "Kumakalat, may paltos o nana", "at": "c3"}, {"icon": "newborn", "text": "Rash sa first six weeks", "at": "c4"}]}], "src": "AAP · NHS · MedlinePlus", "captions": ["Kailan kay pedia?", "Pedia agad kung may lagnat din siya, o mukhang sobrang sakit para sa kanya.", "Kausapin si pedia kung hindi gumaganda o lumalala after two to three days,", "kung kumakalat sa tiyan, likod o braso, o may paltos, nana o sugat,", "o kung nagka-rash siya sa first six weeks niya."]}
```

#### `dprrefs`: the sources: a headline, a checked tag, cards slide in at their beats with a little diaper badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 4, each `{"name", "sub", "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "dprrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.4"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+0.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS at MedlinePlus.", "Links nasa description."]}
```

#### `dprcard`: the closing teal card; under it mom (a woman) and dad (a man) smile over the whole baby girl (bow) kicking on a changing mat in a fresh diaper; hearts float up from 1.2 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3, each `{"text", "at"}` up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "dprcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep244 components -->

<!-- ep243 components -->
#### `sldq`: question hook: a tag, the question; the whole baby girl (bow) in a high chair eyeing a swaying spoon of lugaw, steam curls from a bowl; a "?" bubble pops at askAt; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `ask` | Up to 26, `*teal*` markup. |
| `askAt` | When the bubble pops in. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "sldq", "tag": "READY NA BA?", "ask": "Solids na *ba?*", "askAt": "c1", "chip": "NHS: 3 signs, sabay-sabay", "chipAt": "c2", "captions": ["Kailan ba talaga puwedeng mag-solids si baby?", "Hindi lang edad ang tinitingnan.", "May tatlong signs na dapat sabay-sabay. Ito sila."]}
```

#### `sldpov`: the dad moment: a kitchen; the worried dad (man) holds the whole baby girl (bow) on his lap, lola (a woman, gray bun, glasses) holds out a spoon of lugaw that wags; a name tag; lola's chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 32. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "sldpov", "name": "Kyra", "chip": "Lola: \"Pakainin na ng lugaw!\"", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": ["Isipin mo: four months na si Kyra, at nakatitig siya sa kinakain mo.", "Sabi ni Lola: \"Pakainin mo na ng lugaw, gutom na 'yan!\"", "Ready na ba talaga siya? Kaya nag-research ako."]}
```

#### `sldage`: when: a track with three stops (a bottle, a bottle, a bottle and a bowl) and a marker that slides along it from 0.6 s to 3.6 s; rows with an icon (`bowl`, `no`, `milk`) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `stops` | Exactly 3, each `{"label"}` up to 12. |
| `rows` | 1 to 3, each `{"icon", "text", "at"}`, text up to 40. |
| `src` | Up to 40. |

```json
{"id": "age", "type": "sldage", "title": "Kailan *puwede?*", "stops": [{"label": "Birth"}, {"label": "4 months"}, {"label": "6 months"}], "rows": [{"icon": "bowl", "text": "Around 6 months: solids", "at": "c0+0.8"}, {"icon": "no", "text": "Before 4 months: hindi recommended", "at": "c1"}, {"icon": "milk", "text": "Tuloy ang gatas, dagdag lang ang solids", "at": "c4"}], "src": "WHO · CDC · NHS", "captions": ["Sabi ng WHO, CDC at NHS, around six months nagsisimula ang solids.", "Before four months, hindi recommended, sabi ng CDC.", "Bakit six months? Sabi ng WHO, sa edad na 'yan,", "mas malaki na ang energy at nutrients na kailangan niya kaysa gatas lang.", "Pero tuloy pa rin ang gatas. Dagdag lang ang solids."]}
```

#### `sldsigns`: the signs: three round panels of the whole baby girl (bow) (sitting with her head steady, bringing a ring toy to her mouth, lips pressed after a spoonful) that pop at their rows' beats; a stat chip at statAt; numbered rows (a fourth gets a "+") at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `stat` / `statAt` | Up to 26. |
| `rows` | 1 to 4, each `{"text", "at"}`, up to 32. |
| `src` | Up to 40. |

```json
{"id": "signs", "type": "sldsigns", "title": "Tatlong *signs*", "stat": "NHS: sabay-sabay dapat", "statAt": "c0+1.2", "rows": [{"text": "Nakaupo, steady ang ulo", "at": "c1"}, {"text": "Tingin, dampot, subo", "at": "c2"}, {"text": "Nilulunok, hindi niluluwa", "at": "c3"}, {"text": "Bumubuka ang bibig 'pag inalok", "at": "c4"}], "src": "NHS · CDC", "captions": ["Ito ang tatlong signs, sabi ng NHS. Dapat sabay-sabay, around six months.", "Una: kaya niyang manatiling nakaupo, at steady ang ulo niya.", "Pangalawa: tinitingnan niya ang food, dinadampot, at sinusubo nang kusa.", "Pangatlo: nilulunok niya ang food, hindi niluluwa pabalik.", "Dagdag ng CDC: ibinubuka niya ang bibig kapag inalok mo ng food."]}
```

#### `sldvs`: not a sign vs a sign: two cards (left: the baby girl chewing her fist under a moon; right: the baby girl in a high chair opening her mouth for a spoon), a label and rows each; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `left` / `right` | `{"label"` up to 14, `"rows"` 1 to 3 of `{"text"` up to 24, `"at"}`}. |
| `src` | Up to 40. |

```json
{"id": "vs", "type": "sldvs", "title": "Sign o *normal lang?*", "left": {"label": "HINDI PA SIGN", "rows": [{"text": "Sinusubo ang kamao", "at": "c1"}, {"text": "Mas madalas magising", "at": "c2"}, {"text": "Mas madalas dumede", "at": "c3"}]}, "right": {"label": "SIGN NA", "rows": [{"text": "Tatlong signs, sabay", "at": "c4"}]}, "src": "NHS", "captions": ["Pero ito ang madalas mapagkamalang sign.", "Sinusubo niya ang kamao niya.", {"say": "Mas madalas siyang magising sa /ɡaˈbi/.", "show": "Mas madalas siyang magising sa gabi."}, "O mas madalas siyang humingi ng extra milk feeds.", "Normal na baby behavior 'yan, sabi ng NHS, hindi agad sign na ready siya."]}
```

#### `sldfirst`: the first spoonful: the baby girl (bow) in a high chair, a spoon comes in from 0.6 s every 2.4 s and a dab of lugaw bounces out onto her chin 0.9 s later; rows with an icon (`spit`, `wait`, `nopush`, `one`) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 4, each `{"icon", "text", "at"}`, text up to 36. |
| `src` | Up to 40. |

```json
{"id": "first", "type": "sldfirst", "title": "Unang *subo*", "rows": [{"icon": "spit", "text": "Niluwa? Normal 'yan", "at": "c0+0.8"}, {"icon": "wait", "text": "Palabnawin, o 1-2 weeks ulit", "at": "c2"}, {"icon": "nopush", "text": "Huwag pilitin", "at": "c3"}, {"icon": "one", "text": "Allergen foods: isa-isa, konti", "at": "c4"}], "src": "AAP · NHS", "captions": ["Sa unang mga subo, normal pa ring may maluwa siya.", "Sabi ng AAP, posibleng hindi pa niya kayang itulak ang food sa lalamunan.", "Palabnawin muna, o maghintay ng a week or two, saka subukan ulit.", "Huwag pilitin kapag umiiwas o umiiyak siya.", "Ang allergen foods, isa-isa at konti lang, para makita kung may reaction."]}
```

#### `sldtier`: when to see the pedia: one to three cards with a band (talk teal, now amber, er red) carrying a spoon, rows with an icon tile that bobs (`breath`, `swell`, `eczema`, `preemie`); a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1 to 3, each `{"label"` up to 22, `"tone"` talk/now/er, `"at"`, `"rows"` 1 to 3 of `{"icon", "text"` up to 30, `"at"}`}. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "sldtier", "title": "Kailan kay *pedia?*", "groups": [{"label": "EMERGENCY AGAD", "tone": "er", "at": "c1", "rows": [{"icon": "breath", "text": "Hirap huminga, maga ang dila", "at": "c1+0.4"}]}, {"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c3", "rows": [{"icon": "swell", "text": "Pantal, maga ang lips o mukha", "at": "c3+0.4"}, {"icon": "preemie", "text": "Premature si baby", "at": "c5"}, {"icon": "eczema", "text": "May eczema o food allergy na", "at": "c6"}]}], "src": "NHS", "captions": ["Kailan kay pedia?", "Emergency agad kung after ng new food, hirap siyang huminga,", "o namamaga ang dila o lalamunan niya.", "Kausapin si pedia kung may pantal, namamagang lips o mukha,", "o sumama ang tiyan niya after ng new food.", "At kung premature si baby, tanungin si pedia kung kailan magsisimula.", "May eczema o food allergy na si baby? Tanungin muna si pedia."]}
```

#### `sldrefs`: the sources: a headline, a checked tag, cards that slide in at their beats with a bowl badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | MM/YYYY. |
| `refs` | 1 to 4, each `{"name"` up to 18, `"sub"` up to 20, `"at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "sldrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "WHO", "sub": "who.int", "at": "c1"}, {"name": "CDC", "sub": "cdc.gov", "at": "c1+0.4"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.8"}, {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1+1.2"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "WHO, CDC, NHS at AAP.", "Links nasa description."]}
```

#### `sldcard`: the closing teal card; under it the family at a table: mom (a woman), the baby girl (bow) in her high chair, dad (a man), hearts float up from 1.2 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3, each `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "sldcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep243 components -->

<!-- ep245 components -->
<!-- ep254 components -->
#### `algq`: the belief hook: a tag, the belief as a question; a kitchen scene: the whole baby girl (bow) in a high chair, an egg and a peanut jar pop onto her tray one by one under a pulsing question ring; dad (man) stands by; Lola (a woman, grey bun, glasses) beside them, her "baka ma-allergy!" bubble pops at lolaAt; two bib-shaped MYTH / FACT labels drop in at optsAt. Never shows the verdict. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22. |
| `ask` | Up to 30, `*teal*` markup. |
| `lolaAt` | When Lola's "baka ma-allergy!" bubble pops. |
| `optsAt` | When the two labels drop in. |

```json
{"id": "hook", "type": "algq", "tag": "SABI NG MATATANDA", "ask": "Itlog at mani: *bawal muna?*", "lolaAt": "c1", "optsAt": "c2", "captions": ["Pinag-uusapan na namin ang first foods ni Kyra.", "Sabi ni Lola, \"Huwag munang itlog at mani, baka magka-allergy!\"", "Myth or fact?"]}
```

#### `algwhy`: why people say it: two panels at their beats (Lola (woman) holding an old "payo noon" notebook whose page flips as an idle loop; an egg and a peanut jar behind a pulsing shield while a wall calendar sheds pages one by one); a note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | Exactly 2 of `{"text": up to 22, "at"}`. |
| `note` / `noteAt` | Up to 30. |

```json
{"id": "why", "type": "algwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Payo noon: iwasan muna", "at": "c0+0.4"}, {"text": "Para iwas allergy", "at": "c1"}], "note": "Pero tama pa ba?", "noteAt": "c2", "captions": ["Gets ko si Lola. For many years, ganyan talaga ang advice ng experts:", "iwasan muna ang egg at peanut para hindi magka-allergy.", "Pero ano na ang sabi ng research ngayon?"]}
```

#### `algcheck`: what the sources say: a month timeline (0, 6, 12 months) where a baby spoon slides to 6 and a green check pops, a dashed amber "late" zone past 12 with a pulsing warning sign; labels with leader lines; rows with a source chip; an empty verdict box at blankAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | 1 to 3 of `{"src": up to 12, "text": up to 32, "at"}`. |
| `blank` / `blankAt` | Up to 20. |

```json
{"id": "check", "type": "algcheck", "title": "Sabi ng *research*", "rows": [{"src": "AAP", "text": "Walang benefit ang pag-delay", "at": "c1"}, {"src": "AAP · NHS", "text": "Late na simula: baka mas risky", "at": "c2"}, {"src": "AAP · NHS", "text": "Around 6 months: puwede na", "at": "c4"}], "blank": "Verdict: ?", "blankAt": "c5", "captions": ["So I looked it up. Sabi ng AAP, walang benefit", "ang pag-delay sa egg at peanut.", "Sabi pa ng NHS, 'pag na-delay lampas six to twelve months,", "baka tumaas pa ang risk.", "Puwede na sila around six months, kasama ng ibang solids.", "Sa amin, wala pang six months si Kyra, kaya hintay muna."]}
```

#### `algday`: how to start: a key tag; `times` (4 to 8 short day labels); two strips, each a card with a label, one box per day (`slots`: a food icon (egg, nut, fish, milk, wheat) for a new-food day, or 0 for a wait day with a little hourglass) that pop in one by one from the strip's beat, and a note; a closing note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `tag` | Up to 22. |
| `times` | 4 to 8 day labels, up to 6 each. |
| `strips` | Exactly 2 of `{"label": up to 16, "slots": one per day, a food (egg, nut, fish, milk, wheat) or 0 (a wait day), "note": up to 24, "at"}`. |
| `note` / `noteAt` | Up to 40. |

```json
{"id": "day", "type": "algday", "title": "Paano *simulan?*", "tag": "Isang bagong food lang", "times": ["Day 1", "Day 2", "Day 3", "Day 4"], "strips": [{"label": "Isa-isa muna", "slots": ["egg", 0, "nut", 0], "note": "konti lang, tapos hintay", "at": "c0"}, {"label": "Kapag okay na", "slots": ["egg", "nut", "egg", "nut"], "note": "ituloy, gawing regular", "at": "c2"}], "note": "Para alam mo kung alin ang nag-react.", "noteAt": "c3", "captions": ["Paano simulan? Isang bagong allergy food lang, at konti muna.", "Maghintay ng at least isang araw bago mag-try ng susunod, sabi ng AAP.", "Kapag okay siya, ituloy lang, gawing regular sa diet niya.", "Kasi kung may mag-react, alam mo kung alin."]}
```

#### `algstamp`: the verdict: two bibs labelled MYTH and FACT hang from a clothesline with clothespins and flap in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 30, `*teal*` markup. |
| `verdict` | `MYTH` or `FACT`. |
| `stampAt` | When the stamp lands. |
| `label` / `labelAt` | Up to 44, `*teal*` markup. |
| `src` | Up to 40. |

```json
{"id": "verdict", "type": "algstamp", "ask": "Itlog at mani: *bawal muna?*", "verdict": "MYTH", "stampAt": "c1", "label": "Around 6 months: *puwede na, paisa-isa*", "labelAt": "c2", "src": "AAP · NHS", "captions": [{"say": "So, bawal ba muna ang itlog at mani? /ˈtama/ ba si Lola?", "show": "So, bawal ba muna ang itlog at mani? Tama ba si Lola?"}, "Myth!", "Hindi kailangang i-delay. Around six months, puwede na,", "basta paisa-isa."]}
```

#### `algdo`: how to prepare: dad (man) holds the whole baby girl (bow) beside a little table with a bowl; at boomAt a whole peanut drops beside the bowl, a red "choking!" tag pops and the peanut shakes; rows with moving icons (egg: a cooked egg half, pb: a peanut butter jar with a spoon, nowhole: a whole peanut with a pulsing red cross) and a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 22, `*teal*` markup. |
| `rows` | 1 to 3 of `{"icon": egg, pb or nowhole, "text": up to 34, "at"}`. |
| `boomAt` | When the whole peanut has dropped and the "choking!" tag pops. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "algdo", "title": "Paano *ihanda?*", "rows": [{"icon": "egg", "text": "Itlog: lutong-luto", "at": "c0+0.6"}, {"icon": "pb", "text": "Peanut butter: konti, palabnawin", "at": "c1"}, {"icon": "nowhole", "text": "Bawal ang buong mani", "at": "c3"}], "src": "AAP · NHS", "boomAt": "c4", "captions": ["Paano ihanda? Ang itlog, lutong-luto, like scrambled o hard-boiled.", "Ang peanut butter, konti lang.", "Ihalo at palabnawin sa cereal, yogurt o dinurog na prutas.", "Pero huwag ang buong mani, sabi ng AAP.", "Choking hazard 'yan sa baby."]}
```

#### `algtier`: when to get help: one to three cards (a teal striped band for talking to the pedia first, an amber one for stop and pedia right away, a red one for emergency), each with a mono label and rows at their beats with a round badge whose icon moves (eczema: a baby face with dry patches, hives: a baby face with red bumps, breath: a baby face with a red throat ring) and a source line per card. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 22, `*teal*` markup. |
| `groups` | 1 to 3 of `{"label": up to 22, "tone": red, amber or teal, "src": up to 40, "rows": 1 to 3 of {"icon": eczema, hives or breath, "text": up to 40, "at"}}`. |

```json
{"id": "flags", "type": "algtier", "title": "Kailan *si pedia?*", "groups": [{"label": "KAUSAPIN MUNA SI PEDIA", "tone": "teal", "src": "AAP · NHS", "rows": [{"icon": "eczema", "text": "Eczema o allergy: si baby o ang family", "at": "c0+0.4"}]}, {"label": "STOP + PEDIA AGAD", "tone": "amber", "src": "AAP · NHS", "rows": [{"icon": "hives", "text": "Pantal, pagsusuka, namagang labi", "at": "c3"}]}, {"label": "EMERGENCY AGAD", "tone": "red", "src": "NHS", "rows": [{"icon": "breath", "text": "Hirap huminga, namagang dila o lalamunan", "at": "c5"}]}], "captions": ["Kung may eczema o food allergy si baby,", "o may allergy, eczema, asthma o hay fever sa family,", "kausapin muna si pedia bago simulan.", {"say": "Kapag nagkapantal, /nɐɡˈsuka/, o namaga ang /ˈlabiʔ/ niya,", "show": "Kapag nagkapantal, nagsuka, o namaga ang labi niya,"}, "itigil ang food at pedia agad.", "Hirap huminga o namaga ang dila o lalamunan?", "Emergency agad, dalhin sa ER."]}
```

#### `algrefs`: the sources: a headline, a checked tag, cards that slide up at their beats with a round egg badge carrying the number; a chip at chipAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 4 of `{"name": up to 18, "sub": up to 22, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "algrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "01/2027", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "Food allergies", "at": "c1+0.6"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP at NHS.", "Links nasa description."]}
```

#### `algcard`: the closing teal card; under it dad (man) holds the whole baby girl (bow) beside a high chair with a little bowl on its tray; hearts float up. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "algcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep254 components -->

<!-- ep251 components -->
#### `tgtq`: the belief hook: a tag, the belief as a question; a noon scene: a window with a sun whose four ray groups light up one by one and a wall clock at twelve with a pulsing ring; dad (man) holds the whole baby girl (bow); Lola (a woman, grey bun, glasses) beside them, her "tirik ang araw!" bubble pops at lolaAt; two parasol-topped MYTH / FACT labels drop in at optsAt. Never shows the verdict. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22. |
| `ask` | Up to 30, `*teal*` markup. |
| `lolaAt` | When Lola's bubble pops. |
| `optsAt` | When the two labels drop in. |

```json
{"id": "hook", "type": "tgtq", "tag": "SABI NG MATATANDA", "ask": "Bawal sa *tanghaling tapat?*", "lolaAt": "c1", "optsAt": "c2", "captions": ["Twelve noon, palabas na sana kami ni Kyra.", "Sabi ni Lola, \"Huwag! Tirik ang araw!\"", "Huwag daw ilabas si baby sa tanghaling tapat. Myth or fact?"]}
```

#### `tgtwhy`: why people say it: two panels at their beats (Lola (woman) fanning herself under a blazing sun with a pulsing sweat drop; the whole baby girl (bow) in a hooded stroller while four heat waves drop in over her and a question mark bobs); a note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | Exactly 2 of `{"text": up to 22, "at"}`. |
| `note` / `noteAt` | Up to 30. |

```json
{"id": "why", "type": "tgtwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Tanghali: pinakamainit", "at": "c0+0.4"}, {"text": "Kaya iniiwas si baby", "at": "c1"}], "note": "Pero tama ba?", "noteAt": "c2", "captions": ["Gets ko si Lola. Sa tanghali, ramdam natin ang pinakamatinding init.", "Kaya gusto niyang protektahan si baby.", "Pero may basehan ba talaga?"]}
```

#### `tgtcheck`: what the sources say: a sun sends ray dashes down onto a thick "adult" and a thin "baby" skin swatch whose top glows pink; labels with leader lines; rows with a source chip; an empty verdict box at blankAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | 1 to 3 of `{"src": up to 12, "text": up to 32, "at"}`. |
| `blank` / `blankAt` | Up to 20. |

```json
{"id": "check", "type": "tgtcheck", "title": "Sabi ng *research*", "rows": [{"src": "AAP", "text": "10AM-4PM: pinakamatindi ang UV", "at": "c1"}, {"src": "AAP", "text": "Mas manipis ang skin ni baby", "at": "c2"}, {"src": "AAP · NHS", "text": "Under 6 months: iwas sa araw", "at": "c3"}], "blank": "Verdict: ?", "blankAt": "c4", "captions": ["So I looked it up. Sabi ng AAP, pinakamalakas ang UV rays", "from ten in the morning to four in the afternoon.", "Mas manipis pa ang skin ni baby, kaya mas mabilis masunog.", "At sabi ng AAP at NHS, under six months,", "iwas talaga sa direct sunlight."]}
```

#### `tgthours`: times of day: a key tag; `times` (4 to 8 short time labels); two strips, each a card with a label, one box per time (`slots`, 1 = shade time: a parasol on a warm box, 0 = a faded sun) that pop in one by one from the strip's beat, and a note; a closing note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `tag` | Up to 22. |
| `times` | 4 to 8 time labels, up to 6 each. |
| `strips` | Exactly 2 of `{"label": up to 16, "slots": one 0/1 per time (1 = shade time), "note": up to 24, "at"}`. |
| `note` / `noteAt` | Up to 40. |

```json
{"id": "hours", "type": "tgthours", "title": "Anong *oras?*", "tag": "☂️ = sa lilim lang", "times": ["6AM", "8AM", "10AM", "12NN", "2PM", "4PM"], "strips": [{"label": "6 months pataas", "slots": [0, 0, 1, 1, 1, 0], "note": "lalo na sa 10AM-4PM", "at": "c0"}, {"label": "Under 6 months", "slots": [1, 1, 1, 1, 1, 1], "note": "lilim, kahit anong oras", "at": "c2"}], "note": "Hindi lang tanghali ang dapat iwasan.", "noteAt": "c3", "captions": ["Lampas six months? Iwas pa rin sa araw hangga't kaya,", "lalo na from ten to four.", "Pero kung under six months, sa lilim siya kahit anong oras.", "Kaya hindi lang tanghali ang dapat iwasan."]}
```

#### `tgtstamp`: the verdict: two parasols labelled MYTH and FACT hang from a clothesline with clothespins and flap in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 30, `*teal*` markup. |
| `verdict` | `MYTH` or `FACT`. |
| `stampAt` | When the stamp lands. |
| `label` / `labelAt` | Up to 44, `*teal*` markup. |
| `src` | Up to 40. |

```json
{"id": "verdict", "type": "tgtstamp", "ask": "Bawal sa *tanghaling tapat?*", "verdict": "FACT", "stampAt": "c1", "label": "Under 6 months: *lilim, kahit anong oras*", "labelAt": "c2", "src": "AAP · NHS", "captions": [{"say": "So, huwag ilabas si baby sa tanghaling tapat. /ˈtama/ ba si Lola?", "show": "So, huwag ilabas si baby sa tanghaling tapat. Tama ba si Lola?"}, "Fact!", "At mas strict pa ang research: under six months,", "iwas sa direct sun kahit anong oras."]}
```

#### `tgtdo`: what to do: dad (man) holds the whole baby girl (bow) beside a little sun half behind a cloud; at boomAt a "UV lusot!" tag pops as rays dash through the cloud and the sun shakes; rows with moving icons (shade: a parasol, hat: a wide-brim sun hat, noblanket: a stroller covered by a blanket with a pulsing red cross) and a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 22, `*teal*` markup. |
| `rows` | 1 to 3 of `{"icon": shade, hat or noblanket, "text": up to 34, "at"}`. |
| `boomAt` | When the "UV lusot!" tag pops. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "tgtdo", "title": "Paano *protektahan?*", "rows": [{"icon": "shade", "text": "Lilim: payong o stroller hood", "at": "c0+0.6"}, {"icon": "hat", "text": "Light na long sleeves + sumbrero", "at": "c1"}, {"icon": "noblanket", "text": "Stroller: huwag takpan ng kumot", "at": "c2"}], "src": "AAP · NHS", "boomAt": "c4", "captions": [{"say": "So what do we do? Una, lilim: payong o sunshade ng stroller.", "show": "So what do we do? Una, lilim: payong o sunshade ng stroller."}, "Light na long sleeves, pants, at sumbrerong malapad ang gilid.", "Pero huwag takpan ng kumot ang stroller, sabi ng NHS.", "Puwede siyang mag-overheat.", "And kahit maulap o hazy, may UV pa rin. Presko sa pakiramdam, kaya mas tumatagal tayo sa labas, sabi ng AAP."]}
```

#### `tgttier`: when to get help: one or two cards (a teal striped band for talking to the pedia, a red one for pedia right away), each with a mono label and rows at their beats with a round badge whose icon moves (cream, burn, severe, faint) and a source line per card. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 22, `*teal*` markup. |
| `groups` | 1 or 2 of `{"label": up to 22, "tone": red or teal, "src": up to 40, "rows": 1 to 3 of {"icon": cream, burn, severe or faint, "text": up to 40, "at"}}`. |

```json
{"id": "flags", "type": "tgttier", "title": "Kailan *si pedia?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "teal", "src": "AAP · NHS", "rows": [{"icon": "cream", "text": "Sunscreen, under 6 months?", "at": "c0+0.4"}]}, {"label": "PEDIA AGAD", "tone": "red", "src": "AAP", "rows": [{"icon": "burn", "text": "Nasunog + paltos o lagnat", "at": "c2"}, {"icon": "severe", "text": "Grabe ang sunburn: emergency", "at": "c4"}, {"icon": "faint", "text": "Nahimatay: emergency agad", "at": "c4+1.2"}]}], "captions": ["Under six months at gusto mo ng sunscreen? Kausapin muna si pedia.", "Magkaiba kasi ang sabi ng AAP at NHS dito.", "Pedia agad kung nasunog si baby at may paltos,", "lagnat, o mukhang masama ang pakiramdam niya, sabi ng AAP.", "Emergency agad kung grabe ang sunburn o nahimatay siya."]}
```

#### `tgtrefs`: the sources: a headline, a checked tag, cards that slide up at their beats with a round sun badge carrying the number; a chip at chipAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 4 of `{"name": up to 18, "sub": up to 22, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "tgtrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "01/2027", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "Safety in the sun", "at": "c1+0.6"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP at NHS.", "Links nasa description."]}
```

#### `tgtcard`: the closing teal card; under it dad (man) holds the whole baby girl (bow) beside a hooded stroller and a parasol; hearts float up. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "tgtcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep251 components -->

#### `tbiq`: the belief hook: a tag, the belief as a question; a wall "pupu log" where a clean diaper drops into each of four day boxes and day 4 gets a pulsing ring; dad (man) holds the whole baby girl (bow); Lola (a woman, grey bun, glasses) beside them, her "tibi na 'yan!" bubble pops at lolaAt; two diaper-shaped MYTH / FACT labels drop in at optsAt. Never shows the verdict. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22. |
| `ask` | Up to 30, `*teal*` markup. |
| `lolaAt` | When Lola's bubble pops. |
| `optsAt` | When the two labels drop in. |

```json
{"id": "hook", "type": "tbiq", "tag": "SABI NG MATATANDA", "ask": "Days na walang pupu = *tibi?*", "optsAt": "c2", "lolaAt": "c1", "captions": ["Day four na. Wala pa ring pupu si Kyra.", "Sabi ni Lola, \"Naku, tibi na 'yan!\"", "Narinig mo na ba 'to? Myth or fact?"]}
```

#### `tbiwhy`: why people say it: two panels at their beats (dad (man) with a hand on his tummy beside a one-day calendar page and a pulsing sweat drop; Lola (woman) looking at the whole baby girl on her back in a diaper while four clean diapers drop into a row); a note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | Exactly 2 of `{"text": up to 22, "at"}`. |
| `note` / `noteAt` | Up to 30. |

```json
{"id": "why", "type": "tbiwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Tayo: araw-araw", "at": "c1"}, {"text": "Kaya nag-aalala", "at": "c2"}], "note": "Pero tama ba?", "noteAt": "c2+1.2", "captions": ["Gets ko kung bakit 'yan ang sinasabi.", "Tayo nga, isang araw lang na walang pupu, uncomfortable na.", "Kaya natural lang mag-alala. Pero tama ba?"]}
```

#### `tbicheck`: what the sources say: an upside-down milk bottle drips milk drops into a big funnel while only a tiny crumb falls out into a diaper; labels with leader lines; rows with a source chip; an empty verdict box at blankAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | 1 to 3 of `{"src": up to 12, "text": up to 32, "at"}`. |
| `blank` / `blankAt` | Up to 20. |

```json
{"id": "check", "type": "tbicheck", "title": "Sabi ng *research*", "rows": [{"src": "NHS", "text": "Breastfed, 6 weeks+: dumadalang", "at": "c1"}, {"src": "AAP", "text": "Ilang araw, minsan 1 week", "at": "c2"}, {"src": "AAP", "text": "Konti lang ang solid waste", "at": "c3+0.4"}], "blank": "Verdict: ?", "blankAt": "c4+0.6", "captions": ["So I looked it up. Sabi ng NHS, paglampas ng six weeks,", "pwedeng dumalang ang pupu ng breastfed baby.", "Sabi ng AAP, minsan ilang araw, even a week.", "Bakit? Breast milk leaves very little solid waste.", {"say": "Konti lang talaga ang /natitiˈɾa/.", "show": "Konti lang talaga ang natitira."}]}
```

#### `tbivs`: two feeding types side by side: an "example only" tag; two week strips, each a card with a label, seven day boxes (1 = a used diaper, 0 = a faded clean one) that pop in one by one from the strip's beat, and a note; a closing note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `tag` | Up to 22. |
| `strips` | Exactly 2 of `{"label": up to 16, "days": seven 0/1, "note": up to 24, "at"}`. |
| `note` / `noteAt` | Up to 40. |

```json
{"id": "versus", "type": "tbivs", "title": "Breastfed *vs* formula", "strips": [{"label": "Breastfed", "days": [0, 0, 0, 1, 0, 0, 1], "note": "pwedeng ilang araw", "at": "c0"}, {"label": "Formula", "days": [1, 1, 0, 1, 1, 1, 1], "note": "usually most days", "at": "c1"}], "tag": "Halimbawa lang", "note": "Walang mas magaling. Magkaiba lang.", "noteAt": "c3", "captions": ["Pag formula naman, iba. Sabi ng AAP,", "usually at least once most days,", "minsan one to two days ang pagitan.", "Walang mas magaling dito. Magkaiba lang talaga."]}
```

#### `tbistamp`: the verdict: two diapers labelled MYTH and FACT hang from a clothesline with clothespins and flap in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 30, `*teal*` markup. |
| `verdict` | `MYTH` or `FACT`. |
| `stampAt` | When the stamp lands. |
| `label` / `labelAt` | Up to 44, `*teal*` markup. |
| `src` | Up to 40. |

```json
{"id": "verdict", "type": "tbistamp", "ask": "Days na walang pupu = *tibi?*", "verdict": "MYTH", "stampAt": "c1", "label": "Breastfed, *6 weeks+*, malambot ang pupu", "labelAt": "c2", "src": "AAP · NHS", "captions": ["So, breastfed at ilang araw nang walang pupu. Tibi na ba?", "Myth!", "Basta lampas six weeks na siya, malambot ang pupu,", "at okay siyang dumede at lumaki."]}
```

#### `tbido`: what to check: dad (man) holds the whole baby girl (bow) beside a used diaper on a changing mat that shakes as a "BOOM!" burst pops at boomAt; rows with moving icons (soft: a squishy poop swirl, feed: a milk drop with a heart, weigh: a baby scale whose needle swings) and a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 22, `*teal*` markup. |
| `rows` | 1 to 3 of `{"icon": soft, feed or weigh, "text": up to 34, "at"}`. |
| `boomAt` | When the BOOM burst pops. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "tbido", "title": "Ano ang *i-check?*", "rows": [{"icon": "soft", "text": "Malambot ang pupu", "at": "c1"}, {"icon": "feed", "text": "Okay dumede", "at": "c2"}, {"icon": "weigh", "text": "Tuloy ang weight gain", "at": "c3"}], "src": "AAP", "boomAt": "c4+0.8", "captions": ["So what do we do? Hindi lang days ang bibilangin.", "Tatlo ang i-check: malambot ba ang pupu,", "okay ba siyang dumede,", "at tuloy-tuloy ba ang weight gain niya, sabi ng AAP.", "And be ready: after a few days, madalas malaki ang kasunod!"]}
```

#### `tbitier`: when to get help: one or two cards (a teal striped band for talking to the pedia, a red one for pedia right away), each with a mono label and rows at their beats with a round badge whose icon moves (young, hard, week, blood, pain, sick) and a source line per card. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 22, `*teal*` markup. |
| `groups` | 1 or 2 of `{"label": up to 22, "tone": red or teal, "src": up to 40, "rows": 1 to 3 of {"icon": young, hard, week, blood, pain or sick, "text": up to 40, "at"}}`. |

```json
{"id": "flags", "type": "tbitier", "title": "Kailan *si pedia?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "teal", "src": "NHS · AAP", "rows": [{"icon": "young", "text": "Under 6 weeks: walang pupu in 1-2 days", "at": "c0+0.4"}, {"icon": "hard", "text": "Matigas o parang pellets", "at": "c3"}, {"icon": "week", "text": "Lampas 1 week na", "at": "c4"}]}, {"label": "PEDIA AGAD", "tone": "red", "src": "AAP", "rows": [{"icon": "blood", "text": "May dugo sa pupu", "at": "c5"}, {"icon": "pain", "text": "Masakit mag-pupu", "at": "c5+1.2"}, {"icon": "sick", "text": "Mukhang may sakit", "at": "c6"}]}], "captions": ["Kausapin si pedia kung under six weeks siya", "at walang pupu in one to two days, sabi ng NHS.", {"say": "/baˈka/ kulang ang gatas niya.", "show": "Baka kulang ang gatas niya."}, "Pati kung matigas o parang pellets ang pupu,", "o lampas one week na.", "Pedia agad kung may dugo, masakit mag-pupu,", "o mukhang may sakit siya, sabi ng AAP."]}
```

#### `tbirefs`: the sources: a headline, a checked tag, cards that slide up at their beats with a round diaper badge carrying the number; a chip at chipAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 4 of `{"name": up to 18, "sub": up to 22, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "tbirefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "Breastfeeding", "at": "c1+0.6"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP at NHS.", "Links nasa description."]}
```

#### `tbicard`: the closing teal card; under it dad (man) holds the whole baby girl (bow) beside a stack of clean diapers and a wipes box; hearts float up. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "tbicard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

#### `lmgq`: the belief hook: a tag, the belief as a question; dad (man) holds the whole baby girl (bow), Lola (a woman, grey bun, glasses) touches her hand and holds up a knitted bonnet that bobs; a snowflake pulses by the little hand; two mitten MYTH / FACT labels drop in at optsAt. Never shows the verdict. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22. |
| `ask` | Up to 28, `*teal*` markup. |
| `optsAt` | When the two labels drop in. |

```json
{"id": "hook", "type": "lmgq", "tag": "SABI NG MATATANDA", "ask": "Malamig na kamay = *ginaw?*", "optsAt": "c2", "captions": ["\"Ang lamig ng kamay ni baby,", "nilalamig 'yan, balutin mo pa!\"", "Narinig mo na ba 'to? Myth or fact?"]}
```

#### `lmgwhy`: why people say it: two panels at their beats (a round close-up of the baby girl's tiny pale hand in an adult hand with a pulsing snowflake; the whole baby girl in a crib as a bonnet, mittens, socks and a blanket below her chin drop on one by one); a note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | Exactly 2 of `{"text": up to 22, "at"}`. |
| `note` / `noteAt` | Up to 30. |

```json
{"id": "why", "type": "lmgwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Malamig nga ang kamay", "at": "c0+0.6"}, {"text": "Kaya dagdag na balot", "at": "c2"}], "note": "Pero tama ba?", "noteAt": "c3+0.6", "captions": ["Gets ko kung bakit.", "Madalas, malamig talaga ang kamay at paa ni baby.", "Kaya ang reflex natin: dagdag kumot, bonnet, medyas.", "Makes sense, 'di ba? Pero tama ba?"]}
```

#### `lmgcheck`: what the sources say: the whole baby girl (bow) on her back on a mat; her pale-blue hands and feet warm to pink as her arms and legs wiggle, then cool again; labels with leader lines; rows with a source chip; an empty verdict box at blankAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rows` | 1 to 3 of `{"src": up to 12, "text": up to 30, "at"}`. |
| `blank` / `blankAt` | Up to 20. |

```json
{"id": "check", "type": "lmgcheck", "title": "Sabi ng *research*", "rows": [{"src": "NHS", "text": "Cool na kamay at paa: normal", "at": "c0+0.6"}, {"src": "AAP", "text": "Pink ulit 'pag na-warm up", "at": "c4"}], "blank": "Verdict: ?", "blankAt": "c5+0.6", "captions": ["Sabi ng NHS, 'wag mag-alala", "kung cool ang kamay o paa ni baby. Normal 'yan.", "Sabi ng AAP, pwedeng mas malamig at medyo bluish", "ang kamay at paa ng newborn kaysa sa ibang parte ng katawan.", "Pero bumabalik sa pink kapag na-warm up na siya,", "o kapag ginalaw ang arms at legs niya."]}
```

#### `lmgstamp`: the verdict: two tiny mittens labelled MYTH and FACT hang by clothespins and flap in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 28. |
| `verdict` | `MYTH` or `FACT`. |
| `stampAt` | When the stamp lands. |
| `label` / `labelAt` | Up to 40, `*teal*` markup. |
| `src` | Up to 40. |

```json
{"id": "verdict", "type": "lmgstamp", "ask": "Malamig na kamay = *ginaw?*", "verdict": "MYTH", "stampAt": "c1", "label": "Ang kamay, *hindi ang sukatan*", "labelAt": "c2", "src": "NHS · AAP", "captions": ["So, nilalamig ba si baby dahil malamig ang kamay niya?", "Myth!", "Hindi kamay at paa ang sukatan", "kung giniginaw o naiinitan siya."]}
```

#### `lmgfeel`: how to check: dad (man) holds the whole baby girl (bow); a red X by her hand, then at 0.9 s his hand slides onto her chest (a teal check, warm rings pulse); rows with moving icons (`neck`, `sweat`) and a source chip; a note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rows` | 1 to 3 of `{"icon", "text": up to 34, "src": up to 10, "at"}`. |
| `note` / `noteAt` | Up to 40. |

```json
{"id": "feel", "type": "lmgfeel", "title": "Paano *i-check?*", "rows": [{"icon": "neck", "text": "Dibdib o batok ang damhin", "src": "NHS", "at": "c1"}, {"icon": "sweat", "text": "Pawis, mainit na dibdib, namumula", "src": "AAP", "at": "c3"}], "note": "Overheating: mas mataas ang SIDS risk", "noteAt": "c5", "captions": ["Paano i-check? Sabi ng NHS,", "damhin ang dibdib niya o ang batok.", "Signs na naiinitan siya, sabi ng AAP:", "pawis, mainit na dibdib, o namumulang balat.", "Important 'to, kasi sabi ng AAP at NHS,", "ang overheating, pwedeng magpataas ng risk ng SIDS."]}
```

#### `lmgdo`: what to do: dad (man) holds the whole baby girl (bow) in a onesie plus one light pink layer under a "+1 layer" tag; her bonnet hops off at 1.0 s and lands crossed out at 1.5 s; rows with moving icons (`layer`, `hat`, `less`); a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 3 of `{"icon", "text": up to 40, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "lmgdo", "title": "So what *do we do?*", "rows": [{"icon": "layer", "text": "+1 layer lang kaysa sa suot mo", "at": "c1"}, {"icon": "hat", "text": "Walang bonnet sa loob ng bahay", "at": "c3"}, {"icon": "less", "text": "Mainit o pawisan? Bawasan ang layer", "at": "c5"}], "src": "AAP · NIH · NHS", "captions": ["So what do we do?", "Sabi ng AAP, isang layer lang na dagdag sa suot mo", "sa same na lugar, enough na kay baby.", "'Wag din siyang suotan ng bonnet sa loob ng bahay,", "sabi ng AAP at NIH.", "At kung mainit o pawisan ang balat niya,", "bawasan ang layer ng damit, sabi ng NHS."]}
```

#### `lmgtier`: when to get help: one or two cards (`tone` red = emergency, teal = pedia) with a mono label, rows at their beats with a round badge whose icon moves (`lips`, `breath`, `stay`, `worry`) and a source line per card. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1 to 2 of `{"label": up to 22, "tone", "src": up to 40, "rows": 1 to 3 of {"icon", "text": up to 44, "at"}}`. |

```json
{"id": "flags", "type": "lmgtier", "title": "Kailan *kikilos agad?*", "groups": [{"label": "EMERGENCY AGAD", "tone": "red", "src": "NHS · AAP", "rows": [{"icon": "lips", "text": "Labi, mukha: biglang maputla, blue o grey", "at": "c0+0.4"}, {"icon": "breath", "text": "Hirap huminga", "at": "c2"}, {"icon": "stay", "text": "Blue na balat na hindi nawawala", "at": "c3"}]}, {"label": "PEDIA AGAD", "tone": "teal", "src": "NHS", "rows": [{"icon": "worry", "text": "Nag-aalala ka o mukhang may sakit", "at": "c4"}]}], "captions": ["Emergency agad kung biglang mag-blue, grey o mamutla", {"say": "ang /ˈlabiʔ/, dila o mukha niya, sabi ng NHS,", "show": "ang labi, dila o mukha niya, sabi ng NHS,"}, "kung hirap siyang huminga,", "o kung blue ang balat na hindi nawawala, sabi ng AAP.", "At kung nag-aalala ka o mukhang may sakit siya, pedia agad."]}
```

#### `lmgrefs`: the sources: a headline, a checked tag, cards that slide up at their beats with a round mitten badge carrying the number; a chip at chipAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | MM/YYYY. |
| `refs` | 1 to 4 of `{"name": up to 18, "sub": up to 22, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "lmgrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "SIDS: overheating", "at": "c1+0.5"}, {"name": "NIH", "sub": "Safe to Sleep", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, at NIH.", "Links nasa description."]}
```

#### `lmgcard`: the closing teal card; under it dad (man) holds the whole baby girl (bow) in a light onesie, no bonnet, his hand at the back of her neck; a desk fan turns; hearts float up. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "lmgcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep245 components -->

<!-- ep242 components -->
#### `skgq`: the belief hook: a tag, the belief as a question; a living room where Lola (a woman, grey bun, glasses) in a rocking chair wags a finger and dad (man) kneels holding the whole baby girl (bow) standing on his lap, her bowed legs wobbling; two shoe-tag MYTH / FACT labels drop in at optsAt. Never shows the verdict. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22. |
| `ask` | Up to 28, `*teal*` markup. |
| `optsAt` | When the two labels drop in. |

```json
{"id": "hook", "type": "skgq", "tag": "SABI NG MATATANDA", "ask": "Pinatayo si baby, *sakang?*", "optsAt": "c2", "captions": ["\"Huwag munang patayuin si baby,", "magiging sakang 'yan!\"", "Narinig mo na ba 'to? Myth or fact?"]}
```

#### `skgwhy`: why people say it: two panels at their beats (two adult hands hold the whole baby girl standing while a dashed curve guide beside her bowed legs pulses; Lola (woman) points at the standing baby girl with a "sakang?" bubble that pulses); a note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | Exactly 2 of `{"text": up to 22, "at"}`. |
| `note` / `noteAt` | Up to 30. |

```json
{"id": "why", "type": "skgwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Bowlegged nga tingnan", "at": "c0+0.6"}, {"text": "Akala: dahil pinatayo", "at": "c1"}], "note": "Pero tama ba?", "noteAt": "c2+0.6", "captions": ["Gets ko kung bakit. Maraming baby ang bowlegged tingnan.", "Kaya akala, dahil pinatayo siya nang maaga.", "Makes sense, 'di ba? Pero tama ba?"]}
```

#### `skgcheck`: what the sources say: a round womb inset with the baby girl (bow) curled up, legs folded, rocking gently; an arrow to the toddler girl stepping on a floor line beside footprints; labels with leader lines; rows with a source chip; an empty verdict box at blankAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rows` | 1 to 3 of `{"src": up to 12, "text": up to 30, "at"}`. |
| `blank` / `blankAt` | Up to 20. |

```json
{"id": "check", "type": "skgcheck", "title": "Sabi ng *research*", "rows": [{"src": "NIH", "text": "Born bowlegged: dahil sa womb", "at": "c1"}, {"src": "NIH", "text": "Tumutuwid 'pag naglalakad na", "at": "c3"}], "blank": "Verdict: ?", "blankAt": "c4+0.8", "captions": ["Sabi ng MedlinePlus ng NIH,", "ipinapanganak talagang bowlegged ang baby,", "dahil nakatiklop siya sa loob ng tiyan ni Mommy.", "Nagsisimulang tumuwid ang legs 'pag naglalakad na siya", "at may bigat nang dinadala, mga twelve to eighteen months."]}
```

#### `skgage`: the normal stages: an age track with two or three stops; at each stop's beat a pair of legs pops up (bowed, then knock-kneed for the last, or `legs`: bow / knock / straight) and the toddler girl (bow) walks to it, legs swinging; cards with an age chip, text and a source; a note at noteAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `stops` | 2 to 3 of `{"age": up to 8, "text": up to 24, "src": up to 10, "legs", "at"}`. |
| `note` / `noteAt` | Up to 34. |

```json
{"id": "ages", "type": "skgage", "title": "Normal na *stage*", "stops": [{"age": "0-18 mo", "text": "Bowlegged: very common", "src": "NHS", "at": "c0+0.6"}, {"age": "~2 yrs", "text": "Bowlegged pa, okay lang", "src": "AAP", "at": "c1"}, {"age": "~6 yrs", "text": "Knock-kneed naman", "src": "AAP", "at": "c2"}], "note": "Kadalasan, walang treatment", "noteAt": "c3", "captions": ["Sabi ng NHS, very common 'yan bago mag-eighteen months.", "Sabi ng AAP, maraming bata ang bowlegged hanggang mga two,", "tapos nagiging knock-kneed naman hanggang mga six.", "Usually, variation of normal 'to,", "at walang treatment na kailangan."]}
```

#### `skgstamp`: the verdict: two baby shoes labelled MYTH and FACT hang from a clothesline and swing in turn every 0.5 s until stampAt, then drop away and a round stamp lands; a label at labelAt and a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 28. |
| `verdict` | `MYTH` or `FACT`. |
| `stampAt` | When the stamp lands. |
| `label` / `labelAt` | Up to 40, `*teal*` markup. |
| `src` | Up to 40. |

```json
{"id": "verdict", "type": "skgstamp", "ask": "Sakang dahil *pinatayo?*", "verdict": "MYTH", "stampAt": "c1", "label": "Bowlegged na: *galing sa womb*", "labelAt": "c2", "src": "NIH MedlinePlus · AAP", "captions": ["So, nagiging sakang ba si baby dahil pinatayo nang maaga?", "Myth!", "Bowlegged na talaga si baby mula pa sa womb,", "at tumutuwid ang legs habang lumalaki siya."]}
```

#### `skgdo`: what to avoid and do: dad (man) at a changing table swaddles the baby girl (bow) with her legs bent up and out, her feet kicking gently; rows with moving icons (`brace`: a leg brace crossed out, `wrap`: legs wrapped straight and tight crossed out, `frog`: legs bent up and out with a check); a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1 to 3 of `{"icon", "text": up to 46, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "skgdo", "title": "Iwasan at *gawin*", "rows": [{"icon": "brace", "text": "Brace, special shoes: kadalasan 'di kailangan", "at": "c1"}, {"icon": "wrap", "text": "'Wag ituwid ang legs sa balot", "at": "c3"}, {"icon": "frog", "text": "Swaddle: legs naka-bend up and out", "at": "c5"}], "src": "AAP", "captions": ["Ano ang iwasan?", "Sabi ng AAP, brace, corrective shoes at exercises,", "rarely helpful, at pwedeng makasagabal sa development niya.", "Isa pa: 'wag ituwid ang legs niya at 'wag higpitan ang swaddle.", "Pwede itong mauwi sa hip dysplasia, sabi ng AAP.", "Sa swaddle, dapat nakaka-bend up and out ang legs niya,", "at nakakagalaw ang hips."]}
```

#### `skgtier`: when to see the pedia: one card with a striped teal top band and a mono label; one to four rows at their beats with a rounded-square badge whose icon moves (`curve` bowed legs with a pulsing guide, `worse` an up arrow, `three` a flickering candle on a 3, `short` a height ruler); a source line. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `label` | Up to 24 (default KAUSAPIN SI PEDIA). |
| `rows` | 1 to 4 of `{"icon", "text": up to 34, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "flags", "type": "skgtier", "title": "Kailan *ipakita kay pedia?*", "label": "KAUSAPIN SI PEDIA", "rows": [{"icon": "curve", "text": "Sobrang kurba, o isang side lang", "at": "c0+0.4"}, {"icon": "worse", "text": "Lumalala after 2 years", "at": "c2"}, {"icon": "three", "text": "Bowlegged pa rin after 3 years", "at": "c3"}, {"icon": "short", "text": "Sobrang liit ng height sa edad", "at": "c4"}], "src": "AAP · NIH MedlinePlus", "captions": ["Kausapin si pedia kung sobrang kurba,", "o isang side lang ang bowlegged,", "kung lumalala pagkalipas ng two years,", "kung bowlegged pa rin after three years, sabi ng MedlinePlus,", "o kung unusually short siya para sa edad niya, sabi ng AAP."]}
```

#### `skgrefs`: the sources: a headline, a checked tag, cards that slide up at their beats with a round footprint badge carrying the number; a chip at chipAt. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | MM/YYYY. |
| `refs` | 1 to 4 of `{"name": up to 18, "sub": up to 22, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "skgrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NIH MedlinePlus", "sub": "Bowlegs", "at": "c1+0.5"}, {"name": "NHS", "sub": "Leg & foot problems", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NIH MedlinePlus, at NHS.", "Links nasa description."]}
```

#### `skgcard`: the closing teal card; under it dad (man) bends to hold the hands of the toddler girl (bow) as she steps, her legs swinging; hearts float up. (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "skgcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep242 components -->

<!-- ep241 components -->
#### `balq`: question hook: a tag, the question; the whole baby girl (bow) awake on her tummy on a play mat, a blue-gray spot on her lower back; a magnifying glass sways over it and the spot glows; a "?" bubble pops at askAt; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `ask` | Up to 26, `*teal*` markup. |
| `askAt` | When the bubble pops in. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "balq", "tag": "BALAT O PASA?", "ask": "Pasa ba *'yan?*", "askAt": "c1", "chip": "AAP: 85% ng Asian babies", "chipAt": "c2", "captions": ["Diaper change, tapos may blue-gray sa pwet ni baby.", {"say": "Parang /paˈsaʔ/. Saan galing 'yan?", "show": "Parang pasa. Saan galing 'yan?"}, {"say": "Kadalasan, hindi /paˈsaʔ/ 'yan. Birthmark 'yan, karaniwan sa Asian babies.", "show": "Kadalasan, hindi pasa 'yan. Birthmark 'yan, karaniwan sa Asian babies."}]}
```

#### `balpov`: the dad moment: a nursery; the whole baby girl (bow) on her tummy on a changing table with the spot showing, the worried dad (man) behind the table, lola (a woman, gray bun, glasses) pointing at the spot; a name tag; lola's chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "balpov", "name": "Kyra", "chip": "Lola: \"Uy, may pasa!\"", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": ["Isipin mo: pinapalitan mo ng diaper si Kyra.", {"say": "Biglang sabi ni Lola: \"Uy, may /paˈsaʔ/ si baby!\"", "show": "Biglang sabi ni Lola: \"Uy, may pasa si baby!\""}, "Kinabahan agad ako. Kaya nag-research ako."]}
```

#### `balname`: names it: a name banner and an alias; the baby girl on her tummy with dashed leaders to a round skin close-up where six pigment dots pop into the deep layer from 1.0 s (plops); a stat chip at statAt; lines with a spot bullet; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `name` / `alias` | Up to 18 / 24. |
| `stat` / `statAt` | Up to 24. |
| `lines` | 1-3 of `{"text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "name", "type": "balname", "title": "Ano *'yan?*", "name": "MONGOLIAN SPOT", "alias": "Dermal melanocytosis", "stat": "85% ng Asian babies", "statAt": "c1", "lines": [{"text": "Pigment cells, malalim sa skin", "at": "c3"}, {"text": "Lower back, pwet, braso, binti", "at": "c4"}], "src": "AAP · MedlinePlus · NHS", "captions": ["Ang tawag: dermal melanocytosis. Dati, Mongolian spot.", "Sabi ng AAP, eighty-five percent ng Asian babies", "ang meron nito pagkapanganak.", "Blue-gray siya kasi nasa malalim na part ng skin ang pigment cells.", "Madalas sa lower back at pwet, pero puwede rin sa likod, balikat, braso o binti."]}
```

#### `balvs`: birthmark or bruise: two cards, left a steady blue-gray patch with a swaying calendar, right a bruise cycling purple, green, yellow; a label each and rows with a badge at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `left` / `right` | `{"label": up to 10, "rows": 1-3 of {"text": up to 24, "at"}}`. |
| `src` | Up to 40. |

```json
{"id": "vs", "type": "balvs", "title": "Birthmark o *pasa?*", "left": {"label": "BIRTHMARK", "rows": [{"text": "Mula birth o first weeks", "at": "c1"}, {"text": "Flat, hindi masakit", "at": "c2"}, {"text": "Hindi nagbabago in days", "at": "c4"}]}, "right": {"label": "PASA", "rows": [{"text": "Nagbabago in a few days", "at": "c3"}]}, "src": "MedlinePlus · RCH Melbourne", "captions": [{"say": "Paano malalaman kung birthmark, hindi /paˈsaʔ/?", "show": "Paano malalaman kung birthmark, hindi pasa?"}, "Ang birthmark, nandiyan na mula birth o sa first few weeks.", "Flat, parang normal na skin kapag hinawakan, at hindi masakit.", {"say": "Ang /paˈsaʔ/, nagbabago ang kulay, laki at hugis in a few days.", "show": "Ang pasa, nagbabago ang kulay, laki at hugis in a few days."}, "Ang birthmark, hindi nagbabago in days o weeks."]}
```

#### `balyear`: what to do: a track of three stops with skin swatches whose spot is lighter at each; a marker slides while the track fills from 0.6 s to 3.6 s (a fill); rows with an icon (`ok`, `fade`, `record`); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `stops` | Exactly 3 of `{"label": up to 12}`. |
| `rows` | 1-3 of `{"icon", "text": up to 34, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "balyear", "title": "Ano'ng *gagawin?*", "stops": [{"label": "Birth"}, {"label": "Ilang taon"}, {"label": "Teen"}], "rows": [{"icon": "ok", "text": "Hindi sakit, di kailangang gamutin", "at": "c0+0.8"}, {"icon": "fade", "text": "Kumukupas over the years", "at": "c1"}, {"icon": "record", "text": "Ipa-record kay pedia", "at": "c3"}], "src": "NHS · MedlinePlus", "captions": ["Ano'ng gagawin? Hindi ito sign ng sakit, at walang kailangang treatment.", "Kadalasan, kumukupas siya sa unang ilang taon,", "at halos laging wala na pagdating ng teen years.", "Ipa-check kay pedia at ipa-record sa medical record ni baby,", {"say": "para alam ng lahat na birthmark 'yan, hindi /paˈsaʔ/.", "show": "para alam ng lahat na birthmark 'yan, hindi pasa."}]}
```

#### `balother`: another common birthmark: a name banner; the baby girl's big face with glowing salmon-pink patches on her forehead and eyelids and a neck inset; a stat chip at statAt; rows with a pink bullet; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `name` | Up to 18. |
| `stat` / `statAt` | Up to 24. |
| `rows` | 1-3 of `{"text": up to 26, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "pink", "type": "balother", "title": "Pink sa *noo?*", "name": "SALMON PATCH", "stat": "Up to 80% · AAP", "statAt": "c2", "rows": [{"text": "Noo, talukap o batok", "at": "c0+0.8"}, {"text": "Mas halata 'pag umiiyak", "at": "c3"}, {"text": "Noo o talukap: by age 2", "at": "c4"}], "src": "AAP · NHS", "captions": ["May isa pang karaniwang birthmark: pink o pula sa noo, talukap o batok.", "Salmon patch o stork bite ang tawag.", "Up to eighty percent ng babies, sabi ng AAP.", "Mas halata siya kapag umiiyak si baby.", "Kadalasan, kumukupas by age two kapag nasa noo o talukap.", "Mas matagal kung nasa batok."]}
```

#### `baltier`: when to see the pedia: one to three cards with a band (`talk`, `now`, `er`) carrying a magnifying glass, rows with a bobbing icon tile (`lump`, `face`, `grow`, `doubt`); a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1-3 of `{"label": up to 22, "tone", "at", "rows": 1-3 of {"icon", "text": up to 30, "at"}}`. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "baltier", "title": "Kailan kay *pedia?*", "groups": [{"label": "PEDIA AGAD", "tone": "now", "at": "c1", "rows": [{"icon": "lump", "text": "Pulang bukol, mabilis lumaki", "at": "c1+0.4"}]}, {"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c4", "rows": [{"icon": "face", "text": "Malapit sa mata, ilong, bibig", "at": "c4+0.4"}, {"icon": "grow", "text": "Lumalaki, umiitim, masakit", "at": "c5"}, {"icon": "doubt", "text": "Birthmark o pasa? Di sure", "at": "c6"}]}], "src": "AAP · NHS · RCH Melbourne", "captions": ["Kailan kay pedia?", "Pedia agad kung may nakaumbok na pulang bukol", "na lumabas after birth at mabilis lumaki.", "Posibleng strawberry mark 'yan, at mas maganda ang maagang check.", "Kausapin si pedia kung ang birthmark ay malapit sa mata, ilong o bibig,", "lumalaki, umiitim, umuumbok o masakit,", {"say": "o kung hindi ka sigurado kung birthmark ba o /paˈsaʔ/.", "show": "o kung hindi ka sigurado kung birthmark ba o pasa."}]}
```

#### `balrefs`: the sources: a headline, a checked tag, cards sliding in from the left with a round blue-gray swatch badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | `MM/YYYY`. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "balrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.4"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+0.8"}, {"name": "RCH Melbourne", "sub": "cross-check", "at": "c1+1.2"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, MedlinePlus, at Royal Children's Hospital Melbourne.", "Links nasa description."]}
```

#### `balcard`: the closing teal card; under it the dad (man) on a sofa with the baby girl (bow) on his lap and lola (a woman) beside them, hearts float up from 1.2 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "balcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep241 components -->

<!-- ep240 components -->
#### `cluq`: question hook: a tag, the question; a night wall with a big clock whose minute hand steps round (ticks) ringed by milk drops bunched in its evening hours; the whole baby girl (bow) on a mat below, mouth open and rooting; a milk-drop bubble with "?" pops at askAt; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `ask` | Up to 26, `*teal*` markup. |
| `askAt` | When the bubble pops in. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "cluq", "tag": "CLUSTER FEEDING", "ask": "Dede *na naman?*", "askAt": "c1", "chip": "NHS: very normal 'yan", "chipAt": "c2", "captions": ["Kakadede lang ni baby, dede na naman.", {"say": "Every hour, buong /ɡɐˈbi/. Kulang ba ang gatas?", "show": "Every hour, buong gabi. Kulang ba ang gatas?"}, "Sabi ng NHS, very normal 'yan. Cluster feeding ang tawag."]}
```

#### `clupov`: the dad moment: a night living room (moon window, a clock at nine); the mom (woman, tired) on a sofa holds the whole baby girl (bow) in a pink blanket, the worried dad (man) stands beside them with a sliding sweat drop; a name tag; his chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "clupov", "name": "Kyra", "chip": "Gutom na naman?", "chipAt": "c1", "stop": "Research muna", "stopAt": "c3", "captions": ["One month pa lang si Kyra.", "Kagabi, kakadede lang niya, gutom na naman.", "Nag-alala si Mommy: baka kulang ang gatas niya?", "Kaya nag-research ako."]}
```

#### `cluwhat`: what cluster feeding is: two 24-hour strips from sun to moon, usual (drops spread evenly) and cluster (a night band whose six drops pop on one by one, bunched in the evening), each with a label at its beat; up to three lines with a drop bullet at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 28. |
| `usual` / `cluster` | `{"label": up to 12, "at"}`. |
| `lines` | 1-3 of `{"text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "what", "type": "cluwhat", "title": "Ano ang *cluster feeding?*", "usual": {"label": "KARANIWAN", "at": "c0+0.6"}, "cluster": {"label": "CLUSTER", "at": "c1"}, "lines": [{"text": "Mas madalas, minsan tuloy-tuloy", "at": "c1+1.2"}, {"text": "Usually first 3–4 months", "at": "c2"}, {"text": "Araw, gabi, o pareho", "at": "c3"}], "src": "NHS", "captions": ["Ano ang cluster feeding?", "Gusto ni baby dumede nang mas madalas, minsan halos tuloy-tuloy, for a while.", "Usually sa first three to four months, sabi ng NHS.", {"say": "Puwede sa araw, sa /ɡɐˈbi/, o pareho.", "show": "Puwede sa araw, sa gabi, o pareho."}, {"say": "At puwedeng mas madalas at mas matagal siyang dumede sa /ɡɐˈbi/.", "show": "At puwedeng mas madalas at mas matagal siyang dumede sa gabi."}]}
```

#### `clumilk`: why it happens: the mom (woman) on a sofa feeding the bundled baby girl (bow), a dashed arrow to a milk jar that fills from 0.8 s to 3.8 s; rows with an icon (spurt, signal, catch, bottle) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1-4 of `{"icon", "text": up to 30, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "clumilk", "title": "Bakit *ganito?*", "rows": [{"icon": "spurt", "text": "Growth spurt: ilang araw", "at": "c0+0.8"}, {"icon": "signal", "text": "Bawat dede = gawa pa ng gatas", "at": "c2"}, {"icon": "catch", "text": "Hahabol ang supply", "at": "c3"}, {"icon": "bottle", "text": "Formula? Iwas overfeeding", "at": "c4"}], "src": "NHS", "captions": ["Bakit ganito? Minsan, growth spurt.", "Puwede siyang mag-cluster feed nang ilang araw, sabi ng NHS.", "Bawat dede, signal sa katawan ni Mommy na gumawa pa ng gatas.", "Kapag nakahabol na ang supply, babalik din sa normal.", "Kung formula, puwede rin ang cluster feeding, pero iwasan ang overfeeding.", "Kapag tumatalikod siya o tinutulak ang bote, pahinga muna."]}
```

#### `clusign`: count the diapers: six little diapers pop onto a clothesline one by one from 0.6 s and sway; a day note pill at noteAt; items with a milk-drop badge slide in at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `items` | 2-4 of `{"text": up to 34, "at"}`. |
| `note` / `noteAt` | Up to 20. |
| `src` | Up to 40. |

```json
{"id": "signs", "type": "clusign", "title": "Bilangin ang *diaper*", "items": [{"text": "6+ wet diapers a day", "at": "c1"}, {"text": "Ihi: maputla o halos walang kulay", "at": "c2"}, {"text": "3–4+ poops a day", "at": "c3"}, {"text": "Timbang: si pedia ang tumitimbang", "at": "c4"}], "note": "By day 5–7", "noteAt": "c1", "src": "AAP · Cleveland Clinic", "captions": ["Paano malalaman kung sapat? Bilangin ang diaper, hindi ang dede.", "Sabi ng AAP, by five to seven days old: six or more wet diapers a day,", "maputla o halos walang kulay ang ihi,", "at three to four poops or more a day.", "Pero ang pinakamagandang sukatan: ang timbang ni baby, na chine-check ni pedia."]}
```

#### `cluhelp`: what dad can do: the dad (man) walks in with a tray (a glass of water and a plate) toward the mom (woman) on a sofa holding the bundled baby girl (bow); a 2x2 grid of tiles with a bobbing icon (water, diaper, cheer, cue) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rows` | 1-4 of `{"icon", "text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "dad", "type": "cluhelp", "title": "Ano'ng *kaya* ni Dad?", "rows": [{"icon": "water", "text": "Dalhan ng tubig at pagkain", "at": "c0+1.6"}, {"icon": "diaper", "text": "Ikaw sa diaper at paligo", "at": "c1"}, {"icon": "cheer", "text": "Purihin, i-encourage si Mommy", "at": "c2"}, {"icon": "cue", "text": "Sundan ang cues ni baby", "at": "c3"}], "src": "NHS", "captions": ["Ano'ng magagawa ni Dad? Dalhan si Mommy ng tubig at pagkain.", "Ikaw muna sa diaper change at sa paligo ni baby.", "Purihin at i-encourage si Mommy. Malaking tulong 'yan sa confidence niya.", "At sundan ang cues ni baby. Siya ang gabay kung gaano kadalas at katagal."]}
```

#### `clutier`: when to talk to the pedia: one to three cards with a band (talk teal, now amber, er red) carrying a milk drop, rows with a rounded-square tile whose icon bobs (clock, hungry, diaper, scale); a source line under the title (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1-3 of `{"label": up to 22, "tone": "talk"/"now"/"er", "at", "rows": 1-3 of {"icon", "text": up to 30, "at"}}`. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "clutier", "title": "Kailan kay *pedia?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c1", "rows": [{"icon": "clock", "text": "Lampas 1 week, dede 24/7", "at": "c1+0.4"}, {"icon": "hungry", "text": "Gutom lagi, kahit busog na", "at": "c2"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c3", "rows": [{"icon": "diaper", "text": "Day 5: <6 ihi o <3 poops", "at": "c3+0.4"}, {"icon": "scale", "text": "Pumapayat pa rin after day 5", "at": "c4"}]}], "src": "Cleveland Clinic · AAP · CDC", "captions": ["Kailan kay pedia?", "Kausapin si pedia kung lampas one week na si baby at dede siya nang twenty-four seven, araw-araw,", "o kung parang gutom siya lagi, kahit busog na.", "Pedia agad kung by day five, kulang sa six ang ihi o kulang sa three ang poop a day,", "o kung pumapayat pa rin siya after day five."]}
```

#### `clurefs`: the sources: a headline, a checked tag, cards slide in at their beats with a tilting milk-bottle badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | "MM/YYYY". |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "clurefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "NHS", "sub": "nhs.uk", "at": "c1"}, {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1+0.4"}, {"name": "CDC", "sub": "cdc.gov", "at": "c1+0.8"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+1.2"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "NHS, AAP, CDC, at Cleveland Clinic.", "Links nasa description."]}
```

#### `clucard`: the closing teal card; under it a night sofa: the mom (woman) holds the sleeping baby girl (bow), the dad (man) sits close beside them, a moon in the window; hearts float up from 1.2 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "clucard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep240 components -->

<!-- ep238 components -->
#### `ngitiq`: question hook: a tag, the question; a night nursery, the whole baby girl (bow) asleep on her back on a bassinet with a tiny smile, a sparkle twinkles, z's float up; a heart bubble with a "?" pops at askAt; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `ask` | Up to 26, `*teal*` markup. |
| `askAt` | When the heart bubble pops in. |
| `chip` / `chipAt` | Up to 30. |

```json
{"id": "hook", "type": "ngitiq", "tag": "UNANG NGITI", "ask": "Para sa'kin *'yung ngiti?*", "askAt": "c1", "chip": "AAP: by end of 2nd month", "chipAt": "c2", "captions": ["Ngumiti si baby habang tulog.", "Para sa'yo na ba 'yon?", "Sabi ng AAP, ang first social smile, usually by the end of the second month."]}
```

#### `ngitipov`: the dad moment: a night room with the moon and a glowing lamp; the dad (man) leans over the bassinet where the whole baby girl (bow) sleep-smiles, his heart thought bubble beats (idle); a name tag; his chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "ngitipov", "name": "Kyra", "chip": "Para sa'kin 'yon?", "chipAt": "c2", "stop": "Research muna", "stopAt": "c3", "captions": ["One month pa lang si Kyra.", "Kagabi, habang tulog siya, bigla siyang ngumiti.", "Kinilig ako. Para sa'kin ba 'yon?", "Kaya nag-research ako."]}
```

#### `ngititwo`: two kinds of smile: a reflex card (night, the baby girl (bow) asleep with a little smile, z's) and a social card (day, the baby girl beaming up at the dad (man), hearts), each with a label and up to three lines at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `reflex` / `social` | `{"label": up to 12, "at", "lines": 1-3 of {"text": up to 20, "at"}}`. |
| `src` | Up to 40. |

```json
{"id": "two", "type": "ngititwo", "title": "Dalawang *klase* ng ngiti", "reflex": {"label": "REFLEX", "at": "c1", "lines": [{"text": "First few weeks", "at": "c1+0.5"}, {"text": "Minsan, tulog pa", "at": "c1+1.2"}, {"text": "Gas o gutom", "at": "c2"}]}, "social": {"label": "SOCIAL", "at": "c3", "lines": [{"text": "Sagot sa mukha mo", "at": "c3+0.5"}, {"text": "At sa boses mo", "at": "c3+1.1"}, {"text": "~8 weeks, 2 months", "at": "c4"}]}, "src": "AAP · Cleveland Clinic", "captions": ["May dalawang klase ng ngiti.", "Sa first few weeks, reflex pa lang ang ngiti, minsan habang tulog pa siya.", "Sabi ng AAP, parang sagot ito sa signal sa loob niya, like gas or gutom.", "Ang social smile, sagot na sa mukha at boses mo.", "Around eight weeks, or by the end of the second month, sabi ng Cleveland Clinic at AAP."]}
```

#### `ngitiplay`: how to bring out the smile: the dad (man) holds the whole baby girl (bow) up face to face, music notes float from him and she beams back; rows with a moving icon (face, talk, turns, smile) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 28. |
| `rows` | 1-4 of `{"icon": face, talk, turns or smile, "text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "play", "type": "ngitiplay", "title": "Paano siya *ngingiti?*", "rows": [{"icon": "face", "text": "Harap-harapan, ngitian siya", "at": "c0+0.8"}, {"icon": "talk", "text": "Kausapin, kantahan, basahan", "at": "c1"}, {"icon": "turns", "text": "Sagutin ang sounds niya", "at": "c2"}, {"icon": "smile", "text": "Ngumiti siya? Ngiti agad pabalik", "at": "c3"}], "src": "AAP · CDC", "captions": ["Paano mo siya matutulungan? Harap-harapan, ngitian mo siya.", {"say": "Kausapin, kantahan, at /baˈsahan/ mo siya, sabi ng CDC.", "show": "Kausapin, kantahan, at basahan mo siya, sabi ng CDC."}, "Kapag may sound siya, sagutin mo, parang nag-uusap kayo.", "At kapag ngumiti siya, sagutin mo agad ng masayang ngiti.", "Sabi ng AAP, dito niya nararamdaman na mahalaga siya sa'yo."]}
```

#### `ngiticheck`: the two-month checklist: a clipboard with a smiling baby girl (bow) badge on the clip; each item slides in at its beat and its box ticks 0.3 s later; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `items` | 2-5 of `{"text": up to 28, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "check", "type": "ngiticheck", "title": "By *2 months*, sabi ng CDC", "items": [{"text": "Ngumingiti 'pag kinakausap", "at": "c1"}, {"text": "Tumitingin sa mukha mo", "at": "c1+1.6"}, {"text": "Kumakalma 'pag kinarga", "at": "c2"}, {"text": "May sounds bukod sa iyak", "at": "c3"}, {"text": "Angat ulo 'pag nakadapa", "at": "c3+1.8"}], "src": "CDC milestones · 2 months", "captions": ["Ano pa ang ginagawa ng most babies by two months? Sa CDC checklist:", "ngumingiti kapag kinakausap o nginingitian mo, tumitingin sa mukha mo,", "kumakalma kapag kinausap o kinarga,", "may sounds bukod sa iyak, at naiaangat ang ulo kapag nakadapa sa tummy time."]}
```

#### `ngitikorek`: corrected age for preemies: three calendar tiles (since birth, minus weeks early, equals corrected age) land at their beats with a value and a sub line; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 28. |
| `since` / `early` / `corrected` | `{"value": up to 10, "sub": up to 16, "at"}`. |
| `note` / `noteAt` | Up to 34. |
| `src` | Up to 40. |

```json
{"id": "preemie", "type": "ngitikorek", "title": "Preemie? *Corrected age*", "since": {"value": "4 months", "sub": "mula birth", "at": "c1+0.6"}, "early": {"value": "2 months", "sub": "maagang lumabas", "at": "c2"}, "corrected": {"value": "2 months", "sub": "corrected age", "at": "c2+1.4"}, "note": "Gamitin hanggang 2 years old", "noteAt": "c3", "src": "AAP · Corrected Age For Preemies", "captions": ["Kung premature si baby, gamitin ang corrected age, sabi ng AAP.", "Halimbawa, born at thirty-two weeks: eight weeks, or two months, early.", "Kapag four months old na siya, two months ang corrected age niya, kaya ngayon pa lang siya magsisimulang ngumiti.", "Gamitin 'yan sa first two years."]}
```

#### `ngititier`: when to talk to the pedia: one to three cards with a smiley band (talk teal, now amber, er red) and rows with a round icon badge that wiggles (miss, lost, worry, screen); a stamp at stampAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1-3 of `{"label": up to 22, "tone": talk, now or er, "at", "rows": 1-4 of {"icon": miss, lost, worry or screen, "text": up to 32, "at"}}`. |
| `stamp` / `stampAt` | Up to 26. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "ngititier", "title": "Kailan kay *pedia?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c1", "rows": [{"icon": "miss", "text": "May milestone na wala pa", "at": "c1+0.6"}, {"icon": "lost", "text": "May skill na nawala", "at": "c2"}, {"icon": "worry", "text": "May iba kang worry", "at": "c2+1.2"}, {"icon": "screen", "text": "Itanong: developmental screening", "at": "c3"}]}], "stamp": "Huwag maghintay", "stampAt": "c1", "src": "CDC · AAP", "captions": ["Sa two-month checkup, tinatanong ng AAP pedia: ngumingiti na ba siya?", "Sabi ng CDC, huwag maghintay. Kausapin si pedia kung may milestone na hindi pa niya nagagawa,", "kung may skill na nawala, o kung may iba kang worry.", "At itanong ang developmental screening."]}
```

#### `ngitirefs`: the sources: a headline, a checked tag, cards that drop in at their beats with a round smiley badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | `MM/YYYY`. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "ngitirefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "CDC", "sub": "cdc.gov", "at": "c1+0.5"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, CDC, at Cleveland Clinic.", "Links nasa description."]}
```

#### `ngiticard`: the closing teal card; under it a sunny room: a dad (man) and a mom (woman) lean in beside a mat where the baby girl (bow) beams back; hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "ngiticard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep238 components -->

<!-- ep237 components -->
#### `iriq`: bold-claim hook: a tag, the claim as a question; the whole baby girl (bow) lying on a changing mat, red-faced and straining with her legs drawn up, little effort marks pulse (idle); a "?" bubble pops at askAt and turns into a check at chipAt; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 16. |
| `ask` | Up to 26, `*teal*` markup. |
| `askAt` | When the "?" bubble pops in. |
| `chip` / `chipAt` | Up to 30; the check draws over the bubble at chipAt. |

```json
{"id": "hook", "type": "iriq", "tag": "IRI NANG IRI", "ask": "Umiiri si baby, *tibi na?*", "askAt": "c1", "chip": "AAP: kadalasan, normal", "chipAt": "c2+0.8", "captions": ["Namumula, umiiri, umiiyak pa habang dumudumi si baby.", "Tibi na ba?", "Sabi ng AAP, kadalasan, normal 'yan sa young babies."]}
```

#### `iripov`: the dad moment: a nursery by day, a changing table; the dad (man) leans over the whole baby girl (bow) who strains red-faced with her legs up, the red cheeks pulse (idle), a thought bubble over the dad; a name tag; his chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "iripov", "name": "Kyra", "chip": "Tibi kaya?", "chipAt": "c2", "stop": "Research muna", "stopAt": "c3", "captions": ["One month pa lang si Kyra.", "Tuwing dumudumi, pulang-pula ang face niya, naka-angat pa ang legs.", "Akala ko, tibi na.", "Kaya nag-research ako."]}
```

#### `iriwhy`: why babies strain: the whole baby girl (bow) lying on her back with a round inset beside her (a little door that slowly learns to open, idle) linked by a dashed leader line, a gravity arrow with a red X; rows with a moving icon (learn, lie, red) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1-3 of `{"icon": learn, lie or red, "text": up to 34, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "why", "type": "iriwhy", "title": "Bakit *umiiri?*", "rows": [{"icon": "learn", "text": "Natututo pa lang mag-relax", "at": "c1"}, {"icon": "lie", "text": "Nakahiga: walang gravity help", "at": "c2"}, {"icon": "red", "text": "Pula, iyak, angat legs: normal", "at": "c3"}], "src": "AAP · MedlinePlus", "captions": ["Bakit? Sabi ng AAP, natututo pa lang siyang i-relax ang muscles sa puwit,", "kasi nine months itong sarado habang nasa tiyan pa siya.", "At nakahiga siya, kaya walang tulong ng gravity.", "Sabi rin ng MedlinePlus: ang pag-iri, iyak at pamumula, hindi ibig sabihin na tibi."]}
```

#### `iritest`: the real test: two diaper cards, ok (teal, a soft round swirl, a check) and no (red, little hard pellets that rattle, an X), each with a label and up to three lines at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 28. |
| `ok` / `no` | `{"label": up to 14, "at", "lines": 1-3 of {"text": up to 22, "at"}}`. |
| `src` | Up to 40. |

```json
{"id": "test", "type": "iritest", "title": "*Malambot* ba?", "ok": {"label": "IRI LANG", "at": "c1", "lines": [{"text": "Malambot", "at": "c1+0.4"}, {"text": "Normal ang laki", "at": "c1+0.9"}, {"text": "Lumalabas din", "at": "c1+1.4"}]}, "no": {"label": "BAKA TIBI", "at": "c2", "lines": [{"text": "Matigas o pellets", "at": "c2+0.4"}, {"text": "Masakit ilabas", "at": "c2+1.4"}, {"text": "May dugo sa tigas", "at": "c3"}]}, "src": "AAP · MedlinePlus · NHS", "captions": ["Ang tunay na tanong: malambot ba ang dumi?", "Kung malambot at normal ang laki, iri lang 'yan, sabi ng AAP.", "Ang tibi, matigas o parang maliliit na bilog na dumi, at masakit ilabas.", "Minsan, may kaunting dugo dahil sa tigas."]}
```

#### `iriweek`: how often: rows at their beats, each a label pill, a little week strip of seven diaper dots that fill in (new: one a day, breast: spread out, bottle: most days) and a moving icon (new, breast, bottle), and its text; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 2-3 of `{"icon": new, breast or bottle, "label": up to 12, "text": up to 30, "at"}`. |
| `note` / `noteAt` | Up to 36. |
| `src` | Up to 40. |

```json
{"id": "often", "type": "iriweek", "title": "Gaano *kadalas?*", "rows": [{"icon": "new", "label": "1st month", "text": "Kadalasan, once a day", "at": "c0+0.8"}, {"icon": "breast", "label": "Breastfed", "text": "1+ mo: ilang araw, OK if soft", "at": "c2"}, {"icon": "bottle", "label": "Formula", "text": "Kadalasan, halos araw-araw", "at": "c4"}], "note": "Newborn, kulang sa once a day? Pedia", "noteAt": "c1", "src": "MedlinePlus · AAP", "captions": ["Gaano kadalas? Sa first month, kadalasan once a day, sabi ng MedlinePlus.", "Kung kulang sa once a day ang newborn, baka kulang siya sa dede, sabi ng AAP.", "After one month, ang breastfed baby, pwedeng ilang araw o one week,", "bago siya dumumi, basta malambot at hindi masakit.", "Ang formula-fed, kadalasan dumudumi at least once sa most days, sabi ng AAP."]}
```

#### `irihelp`: how to help: the dad's (man) hands gently fold the whole baby girl's (bow) knees toward her chest on a changing mat, in a slow loop (a little squat); rows with a moving icon (knees, press, stop, ask) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26. |
| `rows` | 1-4 of `{"icon": knees, press, stop or ask, "text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "help", "type": "irihelp", "title": "Habang umiiri: *tulungan*", "rows": [{"icon": "knees", "text": "Tuhod papunta sa dibdib", "at": "c1"}, {"icon": "press", "text": "Dahan-dahang pindot sa puson", "at": "c2"}, {"icon": "stop", "text": "Wala after few minutes? Tigil", "at": "c3"}, {"icon": "ask", "text": "Laxative/enema/juice? Pedia muna", "at": "c4"}], "src": "AAP · MedlinePlus", "captions": ["Pwede mo siyang tulungan:", "dahan-dahang itiklop ang tuhod niya papunta sa dibdib, parang naka-squat.", "Pwede ring dahan-dahang pindutin ang lower belly.", "Kung wala pa rin after a few minutes, tigil muna.", "At huwag magbigay ng laxative, enema o juice nang walang go ni pedia."]}
```

#### `iritier`: when to get help: one to three diaper-shaped tier cards (a scalloped top band: talk teal, now amber, er red) and rows with a round icon badge that wiggles (hard, days, few, blood, green); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1-3 of `{"label": up to 22, "tone": talk, now or er, "at", "rows": 1-3 of {"icon": hard, days, few, blood or green, "text": up to 32, "at"}}`. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "iritier", "title": "Kailan kay *pedia?*", "groups": [{"label": "PEDIA WITHIN THE DAY", "tone": "talk", "at": "c0", "rows": [{"icon": "hard", "text": "Matigas, masakit, 10+ min na iri", "at": "c1"}, {"icon": "days", "text": "Formula, 3 araw walang dumi", "at": "c2"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c3", "rows": [{"icon": "few", "text": "Newborn, kulang sa once a day", "at": "c3+0.5"}, {"icon": "blood", "text": "Dugo, mahinang sumuso, vomit", "at": "c4"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c5", "rows": [{"icon": "green", "text": "Green na vomit", "at": "c5+0.5"}]}], "src": "AAP · MedlinePlus", "captions": ["Kailan kakausapin si pedia? Within the day,", "kung matigas o masakit ang dumi, o ten minutes nang umiiri, walang lumalabas.", "O kung formula-fed siya at three days nang walang dumi.", "Pedia agad kung newborn na kulang sa once a day dumumi,", "may dugo, mahina siyang sumuso, o nagvo-vomit at iritable siya.", "At kung green ang vomit niya, emergency agad."]}
```

#### `irirefs`: the sources: a headline, a checked tag, cards that slide in from the side at their beats with a round safety-pin badge carrying the number; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | `MM/YYYY`. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "irirefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+0.5"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, MedlinePlus, at NHS.", "Links nasa description."]}
```

#### `iricard`: the closing teal card; under it a sunny room: a dad (man) and a mom (woman) beside the changing mat where the baby girl (bow) kicks and giggles; hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "iricard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep237 components -->

<!-- ep233 components -->
#### `cerq`: the belief hook: a tag, the belief as a question; night with a moon and twinkling stars, Lola (a woman with a grey bun and glasses) tips a cereal box over a bottle on a little table while cereal bits drop in (idle), a dad (man) holds the awake baby girl (bow); two empty bottle-shaped MYTH / FACT labels drop in at optsAt and wobble (Dad Lessons, Myth or fact?)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22. |
| `ask` | Up to 28, `*teal*` markup. |
| `optsAt` | When the two labels drop in. |

```json
{"id": "hook", "type": "cerq", "tag": "SABI NG MATATANDA", "ask": "Cereal sa *dede ni baby?*", "optsAt": "c1", "captions": [{"say": "\"Haluan mo ng cereal ang dede ni baby, para mahimbing ang tulog!\"", "show": "\"Haluan mo ng cereal ang dede ni baby, para mahimbing ang tulog!\""}, {"say": "Gising nang gising si baby sa /ɡɐˈbi/? Myth or fact?", "show": "Gising nang gising si baby sa gabi? Myth or fact?"}]}
```

#### `cerwhy`: why people say it: two panels at their beats (a big bottle with thick cereal bits that bob and an arrow to a sleeping sitting baby girl with a floating z; a tired mom (woman) and dad (man) under a wall clock whose minute hand turns from 0.3 s after the panel); a note at noteAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | Exactly 2 of `{"text": up to 22, "at"}`. |
| `note` / `noteAt` | Up to 30. |

```json
{"id": "why", "type": "cerwhy", "title": "Bakit *sinasabi?*", "rows": [{"text": "Malapot = busog?", "at": "c1"}, {"text": "Puyat na kami", "at": "c2"}], "note": "Pero totoo ba?", "noteAt": "c2+1.4", "captions": ["Gets ko why sinasabi 'to ni Lola.", "Parang mas malapot, mas busog, so mas mahaba raw ang sleep.", "At pagod na pagod na ang puyat na parents. Pero totoo ba?"]}
```

#### `cercheck`: what the sources say: night, a crib with the whole baby girl (bow) lying awake beside a lumpy bottle, dashed lines to a round clock inset whose minute hand turns from 0.8 s; labels outside with leader lines; rows with a source chip slide in at their beats; an empty verdict box at blankAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `rows` | 1-3 of `{"src": up to 12, "text": up to 30, "at"}`. |
| `blank` / `blankAt` | Up to 20. |

```json
{"id": "check", "type": "cercheck", "title": "Sabi ng *research*", "rows": [{"src": "CDC", "text": "Hindi hahaba ang tulog", "at": "c0+0.8"}, {"src": "NHS", "text": "Baby rice: hindi pampatulog", "at": "c1"}], "blank": "Verdict: ?", "blankAt": "c2+1.2", "captions": ["Sabi ng CDC, cereal in the bottle won't make baby sleep longer.", "Sabi naman ng NHS, hindi kailangan ni baby ng baby rice para mas makatulog.", {"say": "At ang pag-start ng solids, hindi rin daw siya patutulugin buong /ɡɐˈbi/.", "show": "At ang pag-start ng solids, hindi rin daw siya patutulugin buong gabi."}]}
```

#### `cerrisk`: why not: exactly two risk cards at their beats (`choke`: a sitting baby girl beside a lumpy bottle under a pulsing warning sign; `weight`: a baby girl on a baby scale whose needle swings from green into red for 1 s from 0.4 s after the card), each with a source chip; a note at noteAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `items` | Exactly 2 of `{"icon", "text": up to 20, "src": up to 14, "at"}`. |
| `note` / `noteAt` | Up to 36. |

```json
{"id": "risk", "type": "cerrisk", "title": "Bakit *hindi pwede?*", "items": [{"icon": "choke", "text": "Pwedeng mabulunan", "src": "AAP · CDC", "at": "c0+1"}, {"icon": "weight", "text": "Sumobra ang timbang", "src": "AAP", "at": "c1"}], "note": "Bilang niya: dami, hindi calories", "noteAt": "c2", "captions": ["Bakit hindi pwede? Sabi ng AAP at CDC, pwedeng mabulunan si baby.", "Sabi pa ng AAP, pwedeng dumami ang nakakain niya at sumobra ang timbang.", "Kasi by instinct, dami ng gatas ang binibilang ni baby, hindi calories."]}
```

#### `cerstamp`: the verdict: two bottles labelled MYTH and FACT shake in turn every 0.5 s until stampAt, then tip away with a milk splash and a round stamp lands (green for FACT); a label at labelAt and a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `ask` | Up to 28, `*teal*` markup. |
| `verdict` | `MYTH` or `FACT`. |
| `stampAt` | When the stamp lands. |
| `label` / `labelAt` | Up to 40. |
| `src` | Up to 40. |

```json
{"id": "verdict", "type": "cerstamp", "ask": "Pampatulog ba ang *cereal?*", "verdict": "MYTH", "stampAt": "c1", "label": "Sa bote: *gatas lang*", "labelAt": "c2", "src": "CDC · AAP · NHS", "captions": ["So, pampatulog ba ang cereal sa dede?", "Myth!", "Sa bote, breast milk o formula lang ang ilalagay, sabi ng NHS."]}
```

#### `cerdo`: what to do: a baby girl (bow) in a high chair with a bottle on the tray, a dad (man) brings a spoon toward her and back while she opens her mouth (idle); rows slide in at their beats with moving icons (`milk`: a bottle and a check, `more`: a bottle and a milk drop with a plus, `spoon`: a 6 calendar and a spoon, `sit`: a sitting baby on a straight dashed line); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, `*teal*` markup. |
| `rows` | 1-4 of `{"icon", "text": up to 32, "at"}`. |
| `src` | Up to 40. |

```json
{"id": "do", "type": "cerdo", "title": "Ano ang *gagawin?*", "rows": [{"icon": "milk", "text": "Bote: gatas lang, walang cereal", "at": "c0+0.8"}, {"icon": "more", "text": "Gutom pa? Minsan, dagdag gatas", "at": "c1"}, {"icon": "spoon", "text": "Solids: mga 6 months, kutsara", "at": "c2"}, {"icon": "sit", "text": "Ready: nakakaupo, steady ulo", "at": "c3"}], "src": "NHS · CDC · AAP", "captions": ["Ano'ng gagawin? Sa bote, gatas lang. Walang cereal, walang asukal.", "Gutom pa rin bago mag-solids? Minsan, konting dagdag na gatas ang tulong, sabi ng NHS.", "Ang solids, mga six months, sabi ng CDC at NHS. At sabi ng AAP, sa kutsara, hindi sa bote.", "Ready siya kapag nakakaupo, steady ang ulo, at nalulunok ang pagkain."]}
```

#### `certier`: when to get help: one to three side-striped cards (`talk` teal, `now` amber, `er` red) with a mono label; rows with a rounded-square badge whose icon nods (`reflux`, `cal`, `worry`, `spoon`); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, `*teal*` markup. |
| `groups` | 1-3 of `{"label": up to 24, "tone", "at", "rows": 1-3 of {"icon", "text": up to 32, "at"}}`. |
| `src` | Up to 40. |

```json
{"id": "flags", "type": "certier", "title": "Kailan *magtatanong?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "reflux", "text": "May reflux? Si pedia muna", "at": "c0+0.3"}, {"icon": "cal", "text": "Solids bago 6 months? Tanong", "at": "c1"}, {"icon": "worry", "text": "Worried sa tulog o timbang?", "at": "c3"}]}], "src": "AAP · CDC", "captions": ["May reflux si baby? Sabi ng AAP, minsan iba ang advice ni pedia, kaya siya muna ang tanungin.", "Gusto mo nang mag-solids nang maaga? Tanong muna kay pedia.", "Hindi recommended ang solids bago four months, sabi ng CDC.", "At kung nag-aalala ka sa tulog o timbang niya, kausapin si pedia."]}
```

#### `cerrefs`: the sources: a headline, a checked tag, cards that slide in from the right at their beats with a little bottle badge carrying the number that tips and settles; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, `*teal*` markup. |
| `checked` | MM/YYYY. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 22, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "cerrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "CDC", "sub": "Infant nutrition", "at": "c1+0.5"}, {"name": "NHS", "sub": "First solid foods", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, CDC, at NHS.", "Links nasa description."]}
```

#### `cercard`: the closing teal card; under it a moon and twinkling stars, a mom (woman) holding the sleeping baby girl (bow) beside a dad (man), hearts float up from 1.2 s every 1.6 s (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "cercard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep233 components -->

<!-- ep228 components -->
#### `tsupq`: number hook: a tag, the ask, three numbered cards with a pacifier each drop in (0.5, 0.8, 1.1 s) and wobble; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12. |
| `ask` | Up to 24, `*teal*` markup. |
| `chip` / `chipAt` | Up to 30; when it slams. |

```json
{"id": "hook", "type": "tsupq", "tag": "TSUPON", "ask": "3 *tsupon* rules", "chip": "Okay, basta may rules", "chipAt": "c1", "captions": ["Tsupon o pacifier: okay ba kay baby?", "Okay siya, pero may three rules na dapat alam mo."]}
```

#### `tsupcry`: the dad moment: a night living room, a side table with a pacifier and a honey jar, a dad (man) rocking the crying baby girl (bow) whose tears drop; a thought bubble with a honey jar and his chip at chipAt; a name tag; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28; the thought bubble pops at the same beat. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "tsupcry", "name": "Kyra", "chip": "Isawsaw daw sa honey?", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": ["Nine p.m., iyak nang iyak si Kyra sa bisig ko.", "May nagsabi, isawsaw daw ang tsupon sa honey para tumahan siya.", "Kaya nag-research muna ako."]}
```

#### `tsupwhen`: when to start: one or two cards slide in at their beats with an icon (`breast` a mom (woman) cradling the baby girl, `bottle` a milk bottle) and a text; a four-week track fills at fillAt; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `cards` | 1-2 of `{"icon": "breast" | "bottle", "text": up to 40, "at"}`. |
| `fillAt` | When the four weeks fill (0.3 s apart). |
| `note` / `noteAt` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "when", "type": "tsupwhen", "title": "Rule 1: *Kailan?*", "cards": [{"icon": "breast", "text": "Breastfed: hintayin maayos na ang dede", "at": "c0+0.6"}, {"icon": "bottle", "text": "Formula: pwede kahit kailan", "at": "c3"}], "fillAt": "c2", "note": "Kadalasan, 3 to 4 weeks", "noteAt": "c2+0.8", "src": "AAP HealthyChildren.org", "captions": ["Rule one: kung breastfed si baby,", "hintayin munang maayos na ang breastfeeding,", "kadalasan mga three to four weeks.", "Kung formula, pwede na kahit kailan, sabi ng AAP."]}
```

#### `tsupnap`: nap and bedtime: a night crib, the baby girl (bow) asleep with a pacifier, z's float; at dropAt the pacifier slips out and an "ok lang" tag pops; rows with a moving icon (`moon`, `drop`, `nope`) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rows` | 1-3 of `{"icon": "moon" | "drop" | "nope", "text": up to 32, "at"}`. |
| `dropAt` | When the pacifier slips out. |
| `src` | Up to 40. |

```json
{"id": "nap", "type": "tsupnap", "title": "Sa *nap at bedtime*", "rows": [{"icon": "moon", "text": "Ialok sa nap at bedtime", "at": "c0+0.6"}, {"icon": "drop", "text": "Nalaglag? Huwag nang ibalik", "at": "c1+0.4"}, {"icon": "nope", "text": "Ayaw niya? Huwag pilitin", "at": "c2"}], "dropAt": "c1", "src": "AAP · NHS", "captions": [{"say": "Ialok ito sa nap at bedtime. Nakakatulong itong pababain ang risk ng S-I-D-S,", "show": "Ialok ito sa nap at bedtime. Nakakatulong itong pababain ang risk ng SIDS,"}, "kahit malaglag pa habang tulog siya. Hindi mo na kailangang ibalik.", "Ayaw niya? Okay lang, huwag pilitin."]}
```

#### `tsupfeed`: not instead of a feed: a hungry baby girl (bow) between a milk bottle that drains and a crossed pacifier; rows with a check (or a red X for `"no": true`) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rows` | 1-3 of `{"text": up to 32, "no": true (optional), "at"}`. |
| `src` | Up to 40. |

```json
{"id": "feed", "type": "tsupfeed", "title": "Gutom? *Dede muna*", "rows": [{"text": "Hindi pamalit sa dede", "no": true, "at": "c0+0.6"}, {"text": "Ialok lang 'pag hindi siya gutom", "at": "c1"}], "src": "AAP HealthyChildren.org", "captions": ["Pero hindi ito pamalit sa dede, at huwag gamitin para i-delay ang feeding.", "Ialok lang kapag sigurado kang hindi siya gutom."]}
```

#### `honeyx`: no honey: a dripping honey jar and a pacifier dipping toward it; at xAt a red X draws across both and a round stamp slams; a stat chip at statAt; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `xAt` | When the X draws. |
| `stamp` | Up to 8 (default BAWAL). |
| `stat` / `statAt` | Up to 30. |
| `note` / `noteAt` | Up to 32. |
| `src` | Up to 40. |

```json
{"id": "honey", "type": "honeyx", "title": "Rule 2: *Walang honey*", "xAt": "c0+0.8", "stamp": "BAWAL", "stat": "Under 1 year old: no honey", "statAt": "c1", "note": "Kahit konting tikim sa tsupon", "noteAt": "c2", "src": "NIH MedlinePlus", "captions": ["Rule two: huwag isawsaw sa honey.", "Sabi ng MedlinePlus, bawal ang honey sa baby na under one year old,", "kahit konting tikim lang sa tsupon,", "kasi pwede itong magdulot ng infant botulism."]}
```

#### `tsupsafe`: safety: a pot with a pacifier bobbing in boiling water, bubbles float; rows with a moving icon (`cord`, `nipple`, `crack`, `boil`) at their beats, red-tinted for `"no": true`; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rows` | 1-4 of `{"icon": "cord" | "nipple" | "crack" | "boil", "text": up to 34, "no": true (optional), "at"}`. |
| `src` | Up to 40. |

```json
{"id": "safe", "type": "tsupsafe", "title": "Rule 3: *Safe na tsupon*", "rows": [{"icon": "cord", "text": "Huwag itali sa leeg, kamay o crib", "no": true, "at": "c0+0.6"}, {"icon": "nipple", "text": "Hindi tsupon ang nipple ng bote", "no": true, "at": "c1"}, {"icon": "crack", "text": "Punit o iba ang kulay? Palitan", "at": "c3"}, {"icon": "boil", "text": "Pakuluan o i-dishwasher muna", "at": "c4"}], "src": "AAP HealthyChildren.org", "captions": ["Rule three: huwag itong itali sa leeg, kamay o crib niya.", "Huwag gawing tsupon ang nipple ng bote,", "baka matanggal at mabulunan siya.", "Kapag punit o nag-iba ang kulay, palitan na.", "At pakuluan o i-dishwasher muna bago niya gamitin."]}
```

#### `tsuptiers`: when to get help: an amber board with one to three tier cards with a coloured top band (`talk` teal, `now` amber, `er` red) and rows with a round pulsing icon badge (`ask`, `suck`, `floppy`, `breath`) (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1-3 of `{"label": up to 22, "tone": "talk" | "now" | "er", "at", "rows": 1-3 of {"icon", "text": up to 34, "at"}}`. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "tsuptiers", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "ask", "text": "Di sigurado kung anong tsupon", "at": "c0+0.4"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c1", "rows": [{"icon": "suck", "text": "Mahinang sumuso o umiyak", "at": "c1+0.4"}, {"icon": "floppy", "text": "Lupaypay ang katawan", "at": "c2"}, {"icon": "breath", "text": "Bumagal o huminto ang hinga", "at": "c2+1.4"}]}], "src": "AAP · NIH MedlinePlus", "captions": ["Hindi sigurado kung anong tsupon ang bibilhin? Kausapin si pedia.", "Kung mahina siyang sumuso o umiyak,", "lupaypay ang katawan, o bumagal o huminto ang hinga niya,", "emergency agad."]}
```

#### `tsuprefs`: the sources: a headline, a checked tag, cards that slide in from the right with a pacifier-shield number badge; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | MM/YYYY. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "tsuprefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NIH", "sub": "MedlinePlus", "at": "c1+0.5"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, MedlinePlus ng NIH, at NHS.", "Links nasa description."]}
```

#### `tsupcard`: the closing teal card; under it a dad (man) rocks the baby girl (bow) asleep with her pacifier, hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "tsupcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep228 components -->

<!-- ep226 components -->
#### `tihayaq`: bold-claim hook: a tag, the claim, three little sleeping baby girls (bow) in a row (on her tummy, on her side, on her back); at okAt the first two fade grey with a small X and the back one gets a glowing teal check; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 12. |
| `ask` | Up to 24, `*teal*` markup. |
| `okAt` | When the back-sleeping baby gets the check and the other two fade. |
| `chip` / `chipAt` | Up to 30; when it slams. |

```json
{"id": "hook", "type": "tihayaq", "tag": "SAFE SLEEP", "ask": "Isang *position* lang", "okAt": "c0+1.6", "chip": "Tihaya, sa bawat tulog", "chipAt": "c1", "captions": ["Padapa, patagilid, o tihaya? Isa lang ang recommended na sleep position ni baby.", "At hindi lang sa gabi, pati sa bawat nap."]}
```

#### `cribnight`: the dad moment: a night nursery (window, moon), the baby girl (bow) asleep on her back in a crib breathing gently, a dad (man) leaning over the rail; a thought bubble with a milk drop at chipAt; a name tag; his chip at chipAt; the stop chip at stopAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `name` | Up to 12. |
| `chip` / `chipAt` | Up to 28; the thought bubble pops at the same beat. |
| `stop` / `stopAt` | Up to 28. |

```json
{"id": "kyra", "type": "cribnight", "name": "Kyra", "chip": "Baka mabulunan siya?", "chipAt": "c1", "stop": "Research muna", "stopAt": "c2", "captions": ["Two a.m., kakatulog lang ni Kyra, nakatihaya siya sa crib.", "Sabi ng iba, padapain daw para hindi mabulunan sa lungad.", "Kaya nag-research muna ako."]}
```

#### `posecards`: positions: two or three cards slide in at their beats, each a little mattress with a whole sleeping baby girl (bow) on her back, side or tummy and a text; an `"ok": true` card gets a teal check, the others a red X; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, `*teal*` markup. |
| `cards` | 2-3 of `{"pose": "back" | "side" | "tummy", "text": up to 30, "ok": true (optional), "at"}`. |
| `note` / `noteAt` | Up to 34. |
| `src` | Up to 40. |

```json
{"id": "pose", "type": "posecards", "title": "Tihaya, *every sleep*", "cards": [{"pose": "back", "text": "Tihaya: pinaka-safe", "ok": true, "at": "c0+0.8"}, {"pose": "side", "text": "Patagilid: delikado rin", "at": "c2"}, {"pose": "tummy", "text": "Padapa: mas mataas ang risk", "at": "c3"}], "note": "Nap at gabi, hanggang 1 year old", "noteAt": "c1", "src": "AAP · NIH Safe to Sleep", "captions": ["Sabi ng AAP at ng NIH: ihiga si baby nang nakatihaya sa bawat tulog,", "nap man o gabi, hanggang one year old.", "Ang patagilid, kasing-delikado ng padapa,", "kasi madali siyang gumulong padapa."]}
```

#### `pipeslide`: spit-up: a name banner at nameAt; a whole baby girl (bow) asleep on her back with a little milk drop by her mouth, dashed lines to a round inset: two straws, the air straw on top, a milk drop slides into the lower straw (a loop); labels outside with leader lines; a stat chip at statAt; a note at noteAt; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `name` / `nameAt` | Up to 24. |
| `stat` / `statAt` | Up to 30. |
| `note` / `noteAt` | Up to 30. |
| `src` | Up to 40. |

```json
{"id": "choke", "type": "pipeslide", "title": "Mabubulunan *ba?*", "name": "Hindi, sabi ng NIH", "nameAt": "c1", "stat": "Nilulunok o inuubo niya", "statAt": "c2", "note": "May reflux? Tihaya pa rin", "noteAt": "c5", "src": "NIH Safe to Sleep · AAP", "captions": ["Paano ang lungad?", "Hindi mabubulunan ang healthy na baby kahit nakatihaya, sabi ng NIH.", "Reflex niya na lunukin o i-ubo ang lungad.", "Kapag nakatihaya, nasa ibabaw ang daanan ng hangin,", "kaya hirap pumasok doon ang lungad.", "Kahit may reflux siya, tihaya pa rin, sabi ng AAP."]}
```

#### `barecrib`: the crib: a crib with a fitted sheet and the baby girl (bow) asleep on her back; a pillow, a blanket, a teddy, a bumper and a side pillow fly out with a red X at outAt; rule rows at their beats (a check, or a red X for "no": true); a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rules` | 1-3 of `{"text": up to 34, "no": true (optional), "at"}`. |
| `outAt` | When the soft things fly out. |
| `src` | Up to 40. |

```json
{"id": "crib", "type": "barecrib", "title": "*Bare* ang crib", "rules": [{"text": "Firm at flat na kutson", "at": "c0+0.6"}, {"text": "Fitted sheet lang", "at": "c0+1.8"}, {"text": "Walang unan sa gilid o positioner", "no": true, "at": "c2"}], "outAt": "c1", "src": "AAP · NIH Safe to Sleep · NHS", "captions": ["Sa crib: firm at flat na kutson, fitted sheet lang.", "Walang unan, kumot, bumper o stuffed toy.", "Pati unan sa gilid o positioner para hindi siya gumulong,", "iwasan, sabi ng NIH."]}
```

#### `roomnear`: where: a bedroom, the parents' bed and the baby's crib right beside it, a heart pulses between them; rows with a moving icon (crib rocks, calendar flips, a crossed sofa) at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `rows` | 1-3 of `{"icon": "crib" | "cal" | "sofa", "text": up to 30, "no": true (optional), "at"}`. |
| `src` | Up to 40. |

```json
{"id": "room", "type": "roomnear", "title": "Kwarto, *hindi kama*", "rows": [{"icon": "crib", "text": "Same room, sariling crib", "at": "c0+0.8"}, {"icon": "cal", "text": "At least first 6 months", "at": "c1"}, {"icon": "sofa", "text": "Huwag sa sofa o armchair", "no": true, "at": "c2"}], "src": "AAP · NIH Safe to Sleep · NHS", "captions": ["Mas safe na kasama siya sa kwarto, pero sa sariling crib, malapit sa kama ninyo,", "for at least the first six months.", "At huwag matulog kasama si baby sa sofa o armchair."]}
```

#### `rollboth`: rolling: a whole baby girl (bow) on a mat rolls from her back to her tummy and back (a loop) between two curved arrows; numbered step rows at their beats; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 24. |
| `steps` | 1-3 of `{"text": up to 36, "at"}`, numbered. |
| `src` | Up to 40. |

```json
{"id": "roll", "type": "rollboth", "title": "Gumugulong *na?*", "steps": [{"text": "Ihiga pa rin nang tihaya", "at": "c0+0.6"}, {"text": "Kaya na both ways? Okay na", "at": "c1"}, {"text": "Stop swaddle 'pag susubok gumulong", "at": "c3"}], "src": "AAP · NIH Safe to Sleep", "captions": ["Gumugulong na siya? Ihiga pa rin nang nakatihaya.", "Kapag kaya na niyang gumulong pabalik-balik nang mag-isa,", "okay na kung saan siya pumwesto.", "At itigil na ang swaddle kapag sinusubukan na niyang gumulong."]}
```

#### `sleeptiers`: when to get help: a night-blue board with one to three tiers (teal 'kausapin si pedia', amber 'pedia agad', red 'emergency agad'), rows with small moving icons; a source line (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `title` | Up to 30. |
| `groups` | 1-3 of `{"label": up to 22, "tone": "talk" | "now" | "er", "at", "rows": 1-3 of {"icon": "ask" | "breath" | "lips" | "wake", "text": up to 36, "at"}}`. |
| `src` | Up to 46. |

```json
{"id": "flags", "type": "sleeptiers", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "ask", "text": "May tanong sa sleep position niya", "at": "c0+0.4"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c1", "rows": [{"icon": "breath", "text": "Hirap huminga o umuungol", "at": "c1+0.4"}, {"icon": "lips", "text": "Asul, gray o maputla ang labi", "at": "c2"}, {"icon": "wake", "text": "Hirap gisingin", "at": "c2+1.6"}]}], "src": "AAP · NHS", "captions": ["May tanong ka sa sleep position niya? Kausapin si pedia.", "Emergency agad kung hirap siyang huminga o umuungol,", "kung asul, gray o maputla ang labi niya, o kung hirap siyang gisingin."]}
```

#### `moonrefs`: the sources: a headline, a checked tag, cards with a crescent-moon number badge that rise in at their beats; a chip at chipAt (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30. |
| `checked` | MM/YYYY. |
| `refs` | 1-4 of `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` / `chipAt` | Up to 28. |

```json
{"id": "sources", "type": "moonrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NIH", "sub": "Safe to Sleep", "at": "c1+0.5"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+1.0"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, Safe to Sleep ng NIH, at NHS.", "Links nasa description."]}
```

#### `tihayacard`: the closing teal card; under it the baby girl (bow) sleeps on her back in a bare crib while a dad (man) watches over the rail and little hearts float up (Dad Lessons)

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1-3 of `{"text": up to 52, "at"}`, `*amber*` markup. |

```json
{"id": "pedia", "type": "tihayacard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

<!-- /ep226 components -->


<!-- ep219 components -->
#### `bumpcount`: bold-number hook: a tag, the ask, a baby face (bow) where tiny white dots pop onto the nose and cheeks while a magnifier hovers, a big number slams in with a label, a note

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters, optional. |
| `ask` | Up to 24, `*teal*` markup. |
| `big` | The number, up to 5 characters; slams at `bigAt`. |
| `label` | Up to 32, optional. |
| `note` | Up to 30, optional; slams at `noteAt`. |

```json
{"id": "hook", "type": "bumpcount", "tag": "SKIN CHECK", "ask": "Butlig sa *ilong?*", "big": "4/10", "label": "newborn, may milia", "bigAt": "c0+0.6", "note": "AAP: kadalasan, normal", "noteAt": "c1", "captions": ["Four in ten newborns, may maliliit na puting butlig sa ilong.", "Normal ba 'yan? Kadalasan, oo, sabi ng AAP."]}
```

#### `mirrorpeek`: the dad moment: a dad (man) holds the baby girl (bow), mom (a woman) leans in with a "?", a zoom circle with a dashed line shows tiny bumps on her cheek, a name tag, mom's chip and the dad's stop chip

| Field | Meaning |
| --- | --- |
| `name` | The baby's name tag, up to 12. |
| `chip` | Mom's line, up to 32, at `chipAt`. |
| `stop` | The dad's stop chip, up to 28, at `stopAt`. |

```json
{"id": "kyra", "type": "mirrorpeek", "name": "Kyra", "chip": "Misis: \"Allergy ba 'yan?\"", "chipAt": "c1", "stop": "Teka, research muna", "stopAt": "c1+1.6", "captions": ["Karga ko si Kyra nang mapansin ko: may butlig sa pisngi niya.", "Tanong ni misis, allergy ba 'yan? Teka, research muna."]}
```

#### `twinbumps`: side by side: two cards, each a zoomed skin circle (milia: white pearls; acne: small red bumps) whose bumps pulse, rows that tick in, a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `cards` | Exactly 2 `{"name", "look", "at", "rows"}`: name up to 14, look `milia` or `acne`, 1 to 3 rows `{"text", "at"}` up to 20. |
| `src` | Up to 40, optional. |

```json
{"id": "what", "type": "twinbumps", "title": "Alin ang *alin?*", "cards": [{"name": "Milia", "look": "milia", "at": "c1", "rows": [{"text": "Tiny, puti", "at": "c1+0.8"}, {"text": "Ilong, pisngi, baba", "at": "c1+1.6"}, {"text": "Mula pagkasilang", "at": "c2"}]}, {"name": "Baby acne", "look": "acne", "at": "c3", "rows": [{"text": "Maliliit, pula", "at": "c3+0.8"}, {"text": "Pisngi, noo, baba", "at": "c3+1.6"}, {"text": "Around weeks 2-5", "at": "c3+2.6"}]}], "src": "AAP · NHS · MedlinePlus (NIH)", "captions": ["First: dalawa ang madalas na butlig ng newborn.", "Milia: tiny white bumps sa ilong, pisngi at baba,", "kadalasan mula pagkapanganak.", "Baby acne naman: maliliit na pulang butlig, lumalabas around two to five weeks.", "Mahigit three in ten newborns ang nagkakaroon nito, sabi ng AAP."]}
```

#### `bumpclock`: when they fade: a month ruler (birth to 6 months), a bar per item grows from its start to its end (a fading dashed tail when `fade` is true), labels, a calendar whose page flips, a note and a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `bars` | 1 to 3 `{"name", "from", "to", "fade", "label", "at"}`: name up to 12, from/to months with 0 <= from < to <= 6, label up to 30. |
| `note` | Up to 30, optional; slams at `noteAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "fade", "type": "bumpclock", "title": "Kailan *nawawala?*", "bars": [{"name": "Milia", "from": 0, "to": 2, "label": "wala na by 1 to 2 months", "at": "c1"}, {"name": "Baby acne", "from": 0.5, "to": 6, "fade": true, "label": "weeks to months, up to 4 to 6", "at": "c2"}], "note": "Hindi kailangang gamutin", "noteAt": "c3", "src": "AAP · NHS · MedlinePlus (NIH)", "captions": ["Second: pareho silang kusang nawawala.", "Ang milia, kadalasan wala na by one to two months.", "Ang baby acne, weeks to months, minsan hanggang four to six months.", "Hindi sila kailangang gamutin, sabi ng NHS."]}
```

#### `dodont`: care: a washcloth dabs a baby's face beside a steaming basin with ripples, a green GAWIN card whose rows tick in, a red IWASAN card whose icons get a red X drawn over them, a note and a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `dos` | 1 to 3 `{"text", "at"}`, up to 30. |
| `donts` | 1 to 3 `{"icon", "text", "at"}`: icon `squeeze`, `oil`, `scrub` or `cream`, text up to 30. |
| `note` | Up to 34, optional, at `noteAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "care", "type": "dodont", "title": "Paano *alagaan?*", "dos": [{"text": "Hugas once a day, maligamgam", "at": "c0+0.8"}, {"text": "Mild baby soap, tapos pat dry", "at": "c1"}], "donts": [{"icon": "squeeze", "text": "Pisilin o kuskusin", "at": "c2"}, {"icon": "oil", "text": "Baby oil, lotion, ointment", "at": "c3"}], "note": "May ipapahid? Tanungin si pedia", "noteAt": "c4", "src": "AAP · Cleveland Clinic", "captions": ["Third: once a day, dahan-dahang hugasan ang mukha ng maligamgam na tubig", "at mild baby soap, tapos pat dry.", "Huwag pisilin o kuskusin.", "Iwasan ang baby oil, lotion at ointment, it can make it worse.", "May gusto kang ipahid? Tanungin muna si pedia."]}
```

#### `skinladder`: when to get help: a clipboard with two or three tiers with a coloured edge (teal kausapin si pedia, amber pedia agad, red emergency agad), rows with small moving skin icons

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | 2 or 3 `{"label", "tone", "at", "rows"}`: label up to 22, tone `talk`, `now` or `er`; 1 to 3 rows `{"icon", "text", "at"}`, icon `worse`, `blister`, `infect`, `fever` or `weak`, text up to 36. |
| `src` | Up to 46, optional. |

```json
{"id": "flags", "type": "skinladder", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "worse", "text": "Hindi gumagaling o lumalala", "at": "c0+0.5"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c1", "rows": [{"icon": "blister", "text": "Maliliit na paltos na may tubig", "at": "c1+0.4"}, {"icon": "infect", "text": "Kumakalat na pula, sugat, nana", "at": "c2"}, {"icon": "fever", "text": "Lagnat, wala pang 12 weeks", "at": "c3"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c4", "rows": [{"icon": "weak", "text": "Hindi gumagalaw o sobrang hina", "at": "c4+0.4"}]}], "src": "AAP HealthyChildren.org · Cleveland Clinic", "captions": ["Kausapin si pedia kung hindi gumagaling o lumalala after a couple of weeks.", "Pedia agad kung may tiny blisters na may clear fluid,", "kung kumakalat ang pamumula, may sugat o nana,", "o may lagnat at wala pang twelve weeks.", "Hindi gumagalaw o sobrang hina? Emergency agad."]}
```

#### `soaprefs`: the sources: a headline, a checked tag, cards with a soap-bar number badge slide in while bubbles rise beside them, a chip

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional, `*teal*` markup. |
| `checked` | The month checked, `"MM/YYYY"`. |
| `refs` | 1 to 4 `{"name", "sub", "at"}`, name up to 18, sub up to 20. |
| `chip` | Up to 28, optional, at `chipAt`. |

```json
{"id": "sources", "type": "soaprefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "AAP", "sub": "HealthyChildren.org", "at": "c1"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+0.6"}, {"name": "MedlinePlus", "sub": "NIH", "at": "c1+1.2"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+1.8"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "AAP, NHS, MedlinePlus, at Cleveland Clinic.", "Links nasa description."]}
```

#### `kisscard`: the closing teal card; under it a dad (man) gives the baby girl (bow) a cheek kiss while hearts float up

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "kisscard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```
<!-- /ep219 components -->

<!-- ep218 components -->
#### `ulanq`: the belief hook: a tag, the belief as a question, a rain cloud dripping beside a sniffly baby (bow) with a tissue box, two empty hanging MYTH / FACT tags that swing

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters, optional. |
| `ask` | The belief as a question, up to 26, `*teal*` markup. |
| `optsAt` | When the two empty tags drop in. |

```json
{"id": "hook", "type": "ulanq", "tag": "SABI NG MATATANDA", "ask": "Sipon 'pag *tag-ulan?*", "optsAt": "c1", "captions": [{"say": "\"Tag-ulan na, uso na naman ang sipon!\"", "show": "\"Tag-ulan na, uso na naman ang sipon!\""}, "Narinig mo na ba 'to? Myth or fact?"]}
```

#### `rainpane`: why people say it: two panels, rain streaking down a window outside, a family indoors (dad a man, mom a woman, the baby) with an "atchoo" bubble and a tissue, a note

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | Exactly 2 `{"text", "at"}` (outside, inside), text up to 20. |
| `note` | Up to 30, optional, at `noteAt`. |

```json
{"id": "why", "type": "rainpane", "title": "Bakit *sinasabi?*", "rows": [{"text": "Sa labas: ulan", "at": "c0+0.4"}, {"text": "Sa loob: atchoo!", "at": "c1"}], "note": "Ano ba talaga ang sanhi?", "noteAt": "c1+2.2", "captions": ["Gets ko kung bakit nila sinasabi.", "Pag umuulan, parang sunod-sunod ang may sipon sa bahay."]}
```

#### `dropscope`: what the sources say: a magnifier slides over a raindrop and finds spiky virus blobs inside the lens (at the second row), rows with a source chip, an empty verdict box

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rows` | 1 to 3 `{"src", "text", "at"}`, src up to 12, text up to 34. |
| `blank` | Up to 20, optional, at `blankAt`. |

```json
{"id": "check", "type": "dropscope", "title": "Sabi ng *research*", "rows": [{"src": "MedlinePlus", "text": "Most common: tag-ulan", "at": "c1"}, {"src": "CDC", "text": "Sanhi: virus, 200+ klase", "at": "c2"}, {"src": "MedlinePlus", "text": "Kalat: ubo, bahing, kamay", "at": "c3"}], "blank": "Verdict: ?", "blankAt": "c5+1", "captions": ["Sabi ng MedlinePlus ng NIH, pwedeng magka-sipon anytime,", "pero most common siya sa winter or rainy seasons.", "Ang sanhi, virus. More than two hundred klase, sabi ng CDC.", "Kumakalat siya sa ubo at bahing,", "at sa kamay na humawak ng laruan o doorknob,", "tapos humawak sa mata, ilong o bibig."]}
```

#### `splashstamp`: the verdict: MYTH and FACT hanging tags take turns swinging, then a round double-ring stamp lands with a splash of drops, a label and a source line

| Field | Meaning |
| --- | --- |
| `ask` | Up to 26, `*teal*` markup. |
| `verdict` | `"MYTH"` (red) or `"FACT"` (green); lands at `stampAt`. |
| `label` | Up to 60, `*teal*` markup, at `labelAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "verdict", "type": "splashstamp", "ask": "Sipon 'pag *tag-ulan?*", "verdict": "FACT", "stampAt": "c1", "label": "Mas uso nga, pero *virus* ang sanhi ng sipon", "labelAt": "c2", "src": "MedlinePlus (NIH) · CDC", "captions": ["So, mas uso ba ang sipon pag tag-ulan?", "Fact!", "Mas uso nga, pero virus ang sanhi ng sipon."]}
```

#### `sinksuds`: what to do: two hands rub under a running tap while soap bubbles float up, numbered rows, an amber note, a source line

| Field | Meaning |
| --- | --- |
| `title` | Up to 28, optional. |
| `rows` | 1 to 3 `{"text", "at"}`, up to 34. |
| `warn` | Up to 34, optional, at `warnAt`. |
| `src` | Up to 40, optional. |

```json
{"id": "do", "type": "sinksuds", "title": "Ano ang *gagawin?*", "rows": [{"text": "Hugas-kamay: punas-sipon, diaper", "at": "c0+0.5"}, {"text": "Hugas din bago kumain o magluto", "at": "c1"}, {"text": "Under 3 months? Ilayo sa may sipon", "at": "c2"}], "warn": "Antibiotics: hindi para sa sipon", "warnAt": "c3", "src": "MedlinePlus (NIH) · AAP", "captions": ["Maghugas ng kamay after magpunas ng sipon at mag-diaper,", "at bago kumain o magluto.", "Kung wala pang three months si baby, ilayo muna siya sa mga may sipon.", "At tandaan, antibiotics don't help sa sipon, kasi virus 'yan."]}
```

#### `umbreltier`: when to get help: two or three stacked tiers under umbrella tabs, rows with small moving icons

| Field | Meaning |
| --- | --- |
| `title` | Up to 30, optional. |
| `groups` | 2 or 3 `{"label", "tone", "at", "rows"}`: label up to 22, tone `talk` (teal, kausapin si pedia), `now` (amber, pedia agad) or `er` (red, emergency agad); 1 or 2 rows `{"icon", "text", "at"}`, icon `call`, `fever`, `diaper`, `lungs` or `ribs`, text up to 38. |
| `src` | Up to 40, optional. |

```json
{"id": "flags", "type": "umbreltier", "title": "Kailan *tatawag?*", "groups": [{"label": "KAUSAPIN SI PEDIA", "tone": "talk", "at": "c0", "rows": [{"icon": "call", "text": "Wala pang 6 months, may sipon", "at": "c0+0.5"}]}, {"label": "PEDIA AGAD", "tone": "now", "at": "c1", "rows": [{"icon": "fever", "text": "Lagnat, wala pang 12 weeks", "at": "c1+0.4"}, {"icon": "lungs", "text": "Hirap huminga, nalinis na ilong", "at": "c2"}]}, {"label": "EMERGENCY AGAD", "tone": "er", "at": "c3", "rows": [{"icon": "lungs", "text": "Hirap na hirap huminga", "at": "c3+0.4"}, {"icon": "ribs", "text": "Humihila ang tadyang sa hinga", "at": "c4"}]}], "src": "AAP HealthyChildren.org", "captions": ["Wala pang six months at may sipon? Kausapin si pedia within a day.", "Pedia agad kung may lagnat at wala pang twelve weeks,", "or hirap huminga kahit nalinis na ang ilong.", "Pero kung hirap na hirap huminga, halos 'di makaiyak,", "or humihila ang tadyang, emergency agad."]}
```

#### `puddlerefs`: the sources: a headline, a checked tag, cards with raindrop number badges that drop in and ripple, a chip

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional, `*teal*` markup. |
| `checked` | The month checked, `"MM/YYYY"`. |
| `refs` | 1 to 3 `{"name", "sub", "at"}`, name up to 18, sub up to 20. |
| `chip` | Up to 28, optional, at `chipAt`. |

```json
{"id": "sources", "type": "puddlerefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "MedlinePlus", "sub": "NIH", "at": "c1"}, {"name": "CDC", "sub": "cdc.gov", "at": "c1+0.6"}, {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1+1.2"}], "chip": "📌 Links nasa description", "chipAt": "c2", "captions": ["Hindi hula. Research 'to.", "MedlinePlus, CDC, at AAP.", "Links nasa description."]}
```

#### `payongcard`: the closing teal card; under it a dad (man) holds an umbrella over the baby while rain falls around them

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20. |
| `lines` | 1 to 3 `{"text", "at"}`, up to 52, `*amber*` markup. |

```json
{"id": "pedia", "type": "payongcard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": 0.4}, {"text": "Iba-iba ang bawat baby.", "at": 1.4}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": 2.2}], "captions": [{"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```
<!-- /ep215 components -->

#### `zerodrop`: bold-number hook: a water glass drains to empty, a big number slams in with its label, a note

| Field | Meaning |
| --- | --- |
| `tag` | Up to 22 characters, optional. |
| `ask` | Up to 24 characters, `*teal*` markup. |
| `big` | The number, up to 4 characters; lands at `bigAt`. |
| `label` | Up to 32, optional. |
| `note` | Up to 30, optional; slams at `noteAt`. |

```json
{"id": "hook", "type": "zerodrop", "tag": "WATER CHECK", "ask": "Tubig bago *6 months?*", "big": "0", "label": "dagdag na tubig, kadalasan", "bigAt": "c0", "note": "Ayon sa WHO at AAP", "noteAt": "c1+0.4", "captions": ["Zero. That's usually how much extra water a baby under six months needs.", "WHO and AAP: gatas lang muna."]}
```

#### `lolacup`: a hot room, a Lola (woman) holds out a cup to the baby in a dad's (man) arms, then the dad's hand says stop

| Field | Meaning |
| --- | --- |
| `name` | The baby's name tag, up to 12. |
| `chip` | Lola's line, up to 32, at `chipAt`. |
| `stop` | The dad's stop chip, up to 28, at `stopAt`. |

```json
{"id": "kyra", "type": "lolacup", "name": "Kyra", "chip": "Lola: \"Painumin mo, mainit!\"", "chipAt": "c0+1", "stop": "Wait lang, check ko muna", "stopAt": "c1+1", "captions": ["Mainit, so Lola wanted to give two-month-old Kyra some water.", "Sabi ko, wait lang, check ko muna."]}
```

#### `milkfill`: a milk drop fills with blue to a line, the percent slams in, drink cards get a coral X

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `pct` | Up to 6, at `pctAt`. |
| `pctLabel` | Up to 26, optional. |
| `nos` | 1 to 3 `{"icon": water|juice|tea, "text": up to 10, "at"}`. |
| `src` | Up to 40, optional. |

```json
{"id": "milk", "type": "milkfill", "title": "May *tubig* na ang gatas", "pct": "~87%", "pctLabel": "tubig ang breast milk", "pctAt": "c0+1", "nos": [{"icon": "water", "text": "Tubig", "at": "c1"}, {"icon": "juice", "text": "Juice", "at": "c1+0.8"}, {"icon": "tea", "text": "Tea", "at": "c1+1.6"}], "src": "WHO · AAP · NHS · Cleveland Clinic", "captions": ["First: may tubig na ang gatas. Breast milk is about eighty-seven percent water.", "So no water, juice or tea before six months."]}
```

#### `eggtummy`: an egg next to a tiny tummy, water pours in and fills it, milk drops bounce off, a coral warning

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `egg` | Up to 32, at `eggAt`. |
| `fill` | Up to 34, at `fillAt`, optional. |
| `warn` | Up to 36, at `warnAt`, optional. |
| `src` | Up to 30, optional. |

```json
{"id": "why", "type": "eggtummy", "title": "Bakit *hindi* puwede?", "egg": "Tiyan ng 1-month-old ≈ itlog", "eggAt": "c0+0.6", "fill": "Busog sa tubig = kulang sa gatas", "fillAt": "c1", "warn": "Sobra = water intoxication", "warnAt": "c2", "src": "AAP · Cleveland Clinic", "captions": ["Why? A one-month-old's tummy is about the size of an egg.", "Water fills it up, so less milk, fewer nutrients.", "Too much water can even cause water intoxication."]}
```

#### `scoopcheck`: a formula tin, a level scoop into a bottle, an extra water jug gets a coral X, do / don't rows

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `rules` | 1 to 3 `{"text": up to 30, "ok": true|false, "at"}`. |
| `src` | Up to 26, optional. |

```json
{"id": "formula", "type": "scoopcheck", "title": "Formula-fed?", "rules": [{"text": "Sundin ang label, eksakto", "ok": true, "at": "c0+0.4"}, {"text": "Walang dagdag na tubig", "ok": false, "at": "c1"}], "src": "AAP", "captions": ["Formula-fed? Follow the label exactly.", "Never add extra water para tumipid."]}
```

#### `sunswitch`: a spinning sun over heat lines, two cards flip in with their own doodles

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `cards` | Exactly 2 `{"label": up to 14, "text": up to 48, "src": up to 16, "at"}`. |

```json
{"id": "hot", "type": "sunswitch", "title": "Paano kung *mainit?*", "cards": [{"label": "BREASTFED", "text": "Mas madalas na dede", "src": "NHS", "at": "c1"}, {"label": "FORMULA-FED", "text": "Pedia muna bago magbigay ng tubig", "src": "AAP · NHS", "at": "c2"}], "captions": ["Second: paano kung mainit?", "Breastfed babies may just want to dede more often.", "Formula-fed? Ask your pedia first bago magbigay ng tubig."]}
```

#### `cupday`: a calendar flips up to the month, a bowl and a little cup that tips for a sip, step chips

| Field | Meaning |
| --- | --- |
| `title` | Up to 24, optional. |
| `month` | Up to 12. |
| `steps` | 1 to 3 `{"text": up to 26, "at"}`. |
| `src` | Up to 30, optional. |

```json
{"id": "six", "type": "cupday", "title": "Kailan *puwede?*", "month": "~6 months", "steps": [{"text": "Kasabay ng solids", "at": "c0+0.6"}, {"text": "Konting sips mula sa cup", "at": "c1"}, {"text": "With meals", "at": "c1+1.4"}], "src": "NHS · Cleveland Clinic", "captions": ["Third: around six months, kapag nag-solids na siya,", "konting sips of water from a cup, with meals."]}
```

#### `wetalarm`: red flags: a PEDIA AGAD bar with a blinking drop, icon rows, a red emergency card

| Field | Meaning |
| --- | --- |
| `title` | Up to 26, optional. |
| `label` | Up to 20, optional. |
| `rows` | 1 to 4 `{"icon": diaper|tears|head, "text": up to 30, "at"}`. |
| `src` | Up to 26, optional. |
| `er` / `erLabel` / `erSrc` | The emergency card: up to 48 / 20 / 26, at `erAt`. |

```json
{"id": "flags", "type": "wetalarm", "title": "Worried na *dehydrated?*", "label": "PEDIA AGAD", "rows": [{"icon": "diaper", "text": "Mas kaunting basang diaper", "at": "c0+1.2"}, {"icon": "tears", "text": "Konti o walang luha", "at": "c1"}, {"icon": "head", "text": "Lubog na bunbunan", "at": "c1+1.8"}], "src": "NHS", "er": "May signs + mas antukin o mahirap gisingin", "erLabel": "EMERGENCY AGAD", "erSrc": "NHS", "erAt": "c2", "captions": ["Worried na dehydrated? Pedia agad if fewer wet diapers than usual,", "few or no tears, or a sunken soft spot sa ulo.", "If she's also sleepier than usual or hard to wake, emergency agad."]}
```

#### `jugrefs`: the sources scene: a water jug fills a step per numbered source

| Field | Meaning |
| --- | --- |
| `headline` | Up to 30, optional. |
| `checked` | `MM/YYYY`. |
| `refs` | 1 to 5 `{"name": up to 18, "sub": up to 20, "at"}`. |
| `chip` | Up to 28, at `chipAt`, optional. |

```json
{"id": "sources", "type": "jugrefs", "headline": "Hindi hula. *Research* 'to.", "checked": "12/2026", "refs": [{"name": "WHO", "sub": "who.int", "at": "c1"}, {"name": "AAP", "sub": "HealthyChildren.org", "at": "c1+0.5"}, {"name": "NHS", "sub": "nhs.uk", "at": "c1+1"}, {"name": "Cleveland Clinic", "sub": "cross-check", "at": "c1+1.5"}], "chip": "📌 Links nasa description", "chipAt": "c1+2.3", "captions": ["Hindi hula. Research 'to.", "WHO, AAP, NHS, and Cleveland Clinic. Links nasa description."]}
```

#### `bottlecard`: the closing teal card; under it the baby holds a milk bottle, feet kick, hearts rise

| Field | Meaning |
| --- | --- |
| `tag` | Up to 20 characters. |
| `lines` | 1 to 3 `{"text": up to 52, "at"}` with `*amber*` markup. |

```json
{"id": "pedia", "type": "bottlecard", "tag": "PARA SIGURADO 💛", "lines": [{"text": "Si pedia pa rin ang *best na kausap.*", "at": "c0"}, {"text": "Iba-iba ang bawat baby.", "at": "c1"}, {"text": "Research ang gabay, *pedia ang may huling salita.*", "at": "c1+1.2"}], "captions": ["Para sigurado, si pedia pa rin ang best na kausap.", {"say": "Dad research lang 'to, hindi kapalit ng pedia.", "show": "Dad research lang 'to, *hindi kapalit ng pedia.*"}]}
```

### Props: visuals for the quiet stretches

Any scene can add up to 4 `props` for moments where the voice keeps talking over a still screen. `build.py` warns
when that happens: any stretch over 5 seconds of narration with nothing new on screen is named with its scene and
timing, so fill it with a prop, another item, or split the scene.

| Kind | Fields | What it shows |
| --- | --- | --- |
| `clock` | `at`, optional `endAt`, `label` (12 characters), `place` (`top` default, or `center`) | An analog clock whose hands race (time passing). `top` sits above a hook or cta headline. |
| `sleep` | `at`, optional `endAt`, `label` (12 characters), `place` (`top` default, or `center`) | A sleepy crescent moon rocking like a cradle, z's floating up, stars twinkling. For naps, bedtime, sleep tracking. |
| `source` | `at`, optional `endAt`, `name` (30 characters), `detail` (44) | A document card with a highlighter swipe across the name. Several stack; give them an `endAt` before the scene's own cards arrive. |

```json
{"id": "rules", "type": "list", "headline": "The *CDC* _rulebook_",
 "captions": ["I read the rulebook.", "The CDC,", "and the Academy of Breastfeeding Medicine.", "Fresh milk: 4 hours out,", "4 days in the ref."],
 "props": [{"kind": "source", "name": "CDC", "detail": "Breast Milk Storage and Preparation", "at": "c1", "endAt": "c3"},
           {"kind": "source", "name": "ABM Protocol #8 (2017)", "detail": "Academy of Breastfeeding Medicine", "at": "c2", "endAt": "c3"}],
 "items": [{"text": "Fresh: 4h out", "at": "c3"}, {"text": "Ref: 4 days", "at": "c4"}]}
```

### Safe zone (doodle look)

TikTok, Instagram Reels and YouTube Shorts draw their tabs, search and the status bar over the top ~290 px. In the
doodle look the logo and series pill sit at y≈290, and every scene and clip is drawn into `#safe`, a 0.908 scale of
the 1080x1920 design (design y 250 lands on 370, the bottom stays at 1560). Captions are unchanged. Scene types
still design on the full frame.

#### `triblame`: a three-way blame hook; three family tiles, each line pops as a bubble and a pointing hand flies to the next person, then a stamp

| Field | Meaning |
| --- | --- |
| `ask` | The question, up to 30 characters (`*teal*`, `_coral_`). |
| `who` | Exactly 3 `{"name": up to 8, "look": "man" \| "woman" \| "lola" \| "lolo"}`, left to right. |
| `says` | Exactly 3 lines up to 22 characters (strings or `{"text", "at"}`); line i is said by `who[i]`, and the hand then points at the next person, whose tile shakes. |
| `stamp`, `stampAt` | Optional coral stamp over the tiles, up to 14 characters; the three tiles shrug as it lands. |

```json
{"id": "hook", "type": "triblame", "ask": "Sino'ng huling *nagpalit?*",
 "who": [{"name": "Papa", "look": "man"}, {"name": "Mama", "look": "woman"}, {"name": "Lola", "look": "lola"}],
 "says": [{"text": "Akala ko ikaw?", "at": "c1"}, {"text": "Ako? Si Lola yata.", "at": "c2"}, {"text": "Kanina pa 'yan, iho.", "at": "c3"}],
 "stamp": "Walang alam 🤷", "stampAt": "c4", "captions": ["…", "…", "…", "…", "…"]}
```

#### `tapgrid`: one-tap logging; a phone with a 2x2 button grid, a finger taps each, it fills and ripples, its row drops into TODAY

| Field | Meaning |
| --- | --- |
| `title` | Headline, up to 22 characters. |
| `btns` | 2 to 4 `{"icon", "label": up to 10, "log": optional row text up to 22, "at"}`. |
| `who` | Optional name on the phone header and each row, up to 8 characters. |
| `stamp`, `stampAt` | Optional amber stamp on the phone's corner, up to 10 characters. |

```json
{"id": "tap", "type": "tapgrid", "title": "One *tap* each", "who": "Papa",
 "btns": [{"icon": "💧", "label": "Pee", "at": "c1"}, {"icon": "🍼", "label": "Feed", "log": "Fridge milk · 2h left", "at": "c2"}],
 "stamp": "1 TAP", "captions": ["One tap.", "Feeding?", "…"]}
```

#### `triphone`: live sync; a database hub wired to three family phones, data packets zip up to the hub and fan out, rows land with a bell

| Field | Meaning |
| --- | --- |
| `hub` | Optional hub label, up to 10 characters (default `Database`). Never a vendor name. |
| `phones` | Exactly 3 `{"name": up to 8, "look"}` (same looks as `triblame`). |
| `events` | 1 to 4 `{"from": 0 \| 1 \| 2, "icon", "text": up to 12, "time": up to 8, "at"}`. At its beat the sender's phone logs the row (teal), a packet zips up its cable, the hub pulses, two packets fan out and the row lands on the other phones with the sender's name and time. |
| `stamp`, `stampAt` | Optional coral stamp under the phones, up to 22 characters. |

`scripts/sfx_from_beats.py` gives each event the full transfer sound: `key` (tap), `zip` (up), `sparkle` (hub), `zip` (fan-out), `blip` + a soft `ding` (landing).

```json
{"id": "sync", "type": "triphone", "phones": [{"name": "Papa", "look": "man"}, {"name": "Mama", "look": "woman"}, {"name": "Lola", "look": "lola"}],
 "events": [{"from": 2, "icon": "💩", "text": "Poop", "time": "2:14 PM", "at": "c1"}], "stamp": "No more \"akala ko\"", "captions": ["…", "…"]}
```

### Visual continuity

When an ending names the next episode ("Next up, sleep tracking"), it shows a visual for that topic, and the next
episode opens on the same visual, so the teaser and the payoff match. Set `next` in episode.json and `build.py`
enforces both halves: it refuses an ending without the prop, and an opening that drops a prop the previous episode
teased. This is for Tiny Toes. AI Dad Hacks episodes stand alone: `build.py` refuses an `"adh"` episode with `next`,
or whose last scene says "next episode", "next week", "next time", "next up" or "abangan". Props by topic so far:

| Topic | Prop | First used |
| --- | --- | --- |
| Sleep, naps, bedtime, sleep tracking | `sleep` (rocking moon, z's, stars) | EP 02 ending |
| Timers, expiry, "3 a.m." moments | `clock` | EP 02 hook |
| Rules, studies, guidelines | `source` | EP 02 rulebook |

In the doodle look, a `clock` or `sleep` prop placed at the top pushes a `title` scene's lines or an `outro`'s cards down to make room; keep such an outro to one card so the cards clear the logo.

A topic with no fitting prop gets a new prop kind (a code change to `scenes.py` and the template), added to this table.

### Motion, transitions and backgrounds

Every scene, whatever its type, has three looks. Name them in the scene when one fits the moment; leave them out and
`build.py` picks one that suits the type and that no other scene in the episode uses yet (only when a pool runs out
does a look come back, and never twice in a row). The picks also shift with the episode number, so back-to-back
episodes differ. `episodes/epNN/build/episode.resolved.json` shows what every scene got.

| Field | Choices |
| --- | --- |
| `motion` | How the headline and main elements come in: `rise` (float up, calm), `pop` (spring from small, numbers), `slide` (sweep from the side, lists), `mask` (wipe up from behind a line, editorial), `blur` (come into focus, reflective), `flip` (flip down on a hinge, reveals), `type` (typed, techy), `drop` (drop in and settle, lively). |
| `transition` | How this scene replaces the one before: `fade`, `push-up`, `push-down`, `zoom`, `zoom-out`, `rise`, `sweep` (a teal panel sweeps across). The first scene just fades in. |
| `bg` | Decoration on the dotted paper: `plain`, `rings`, `doodles`, `grid` (graph paper), `blobs`, `tape` (washi tape). |

While the narration runs, every scene keeps moving: the content drifts and swells slightly and the decoration drifts
the other way, so a long scene never freezes.

For example, a stat scene that should spring in, zoom over the scene before and sit on soft blobs gets
`"motion": "pop", "transition": "zoom", "bg": "blobs"` next to its other fields.

#### The demo episode

`episodes/_demo/episode.json` uses every new type, with text near the limits, as a layout test. Episode folders whose
name starts with `_` are local scratch: the build workflow skips them (nothing is voiced, rendered or sent to Telegram)
and `publish.py` only accepts `epNN`. Render it locally with `python3 build.py _demo` (needs the ElevenLabs keys in
`.env` for the voice; the takes in `episodes/_demo/voice/` are not committed). To look at frames without a full render:
`npx hyperframes@0.10.10 snapshot episodes/_demo/build --at 3,9.5,19.5,26`.

### `posts` (optional)

```json
"posts": {
  "facebook":  {"text": "..."},
  "instagram": {"text": "...", "hashtags": ["#devdad", "babyapp"]},
  "tiktok":    {"text": "...", "hashtags": ["..."]},
  "youtube":   {"title": "...", "description": "..."}
}
```

- Publishing sends `posts.<platform>.text` with the hashtags appended on their own line. A platform without a
  block, or an episode without `posts`, gets `caption`, else `title` (the behavior before `posts` existed).
- `youtube` is never posted by the automation: it is shown in the review message for the manual upload.
- A platform block with empty `text` fails the build with a clear error. A warning (not a failure) is shown when the
  TikTok text is over 2200 characters or Instagram has more than 30 hashtags.

### Channel voice defaults: `voice.json`

```json
{"model": "eleven_v4", "settings": {"stability": 0.5, "similarity": 0.82}, "takes": "single"}
```

Every derived episode uses these unless it sets `voiceModel`, `voiceSettings` or `voiceTakes`. An episode that picks
another model does not inherit these settings (they are tuned for this model). Explicit-timing episodes (ep01) keep the
original per-scene `eleven_multilingual_v2` takes. Editing this file re-voices an episode only when it is next built.

### Layout guards and warnings

`build.py` refuses layouts known to break the frame: more than 2 `taps` in an `app` scene (a third row hides under the
speech bubble) and a `cta` headline over 16 visible characters (it wraps into the handle). It warns, without failing,
on audio tag overuse and on films over 3 minutes (YouTube posts those as regular videos, not Shorts).

## `briefs/`

`briefs/epNN.md` is the writing brief for an episode: **angle**, **language** (English or Taglish), **key lines**,
**caption rationale** (why each platform's text says what it says) and **notes**. It is the place for reasoning that
does not belong in `episode.json`. Briefs are never read by the automation.

## Running things

```bash
python3 build.py ep02 --dry          # free: silent stand-in voice, html, and a contact sheet of frames to check layout
python3 build.py ep02 --html-only    # check an episode and write its html, no render
python3 build.py ep02                # full render: needs node, ffmpeg and a filled .env
for t in tests/test_*.py; do python3 "$t" > /dev/null || echo "FAILED $t"; done
```

Secrets live in GitHub Actions (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `BUFFER_API_KEY`, `UPLOAD_POST_API_KEY`,
`SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`). Repository variables pick the
publisher per network: `PUBLISH_ROUTES` (default `facebook=buffer,instagram=buffer,tiktok=buffer`; a network left out
is not posted, YouTube needs `upload-post`), `UPLOAD_POST_USER` (default `default`), and optional `FACEBOOK_PAGE_ID`,
`YOUTUBE_PRIVACY` (`public`, `unlisted` or `private`), `TIKTOK_AIGC` and `YOUTUBE_SYNTHETIC` (AI-content labels,
default false). A bad route stops the publish before anything is uploaded. For local runs copy `.env.example` to the
gitignored `.env` and fill it in. Never commit or print a value.

Sound effects and the music bed were generated with `template-src/ddd-ep01/scripts/gen_audio.py`. The
`earshot` tool is installed from GitHub only, never from PyPI: `pip install -r requirements-sfx.txt`.

### Sound effects

`python3 scripts/sfx_from_beats.py epNN --write` writes an episode's `sfx` list. Every beat gets its own cue (whoosh per
scene, pops, chips, stamps, rattles, a closing `success`), and every continuous motion gets a cue train spread over its
real duration. `motions.SOUND_MOTIONS` says, for every scene type, what moves and when, copied from the component's
timing in `template/index.html`:

| kind | what moves | sound |
| --- | --- | --- |
| `countup` | a number climbs | `count` blips rising through `count-2..4`, at most 12/s, `ding` on the final value |
| `fill` | a bar, bottle or track fills | `fill`, or `fill-long` for a fill of 1 s or more |
| `drain` | a meter or battery empties | `drain` |
| `clock` | a wall clock or dial turns | `tick`/`tock` every 0.8 s |
| `timer` | a REC or digital timer runs | a soft `tick` every 1 s |
| `typing` | text types itself | a `key` per ~2 characters, timing jittered ±15% |
| `wave` | a mic pulse, waveform, voice orb or sound rings | a low `hum` every 1 s |
| `draw` | a doodle or line draws itself | `scribble`, or `scribble-short` for a stroke under 0.8 s |
| `ring` | a phone rings, an alarm or siren goes | `ring` |
| `scroll` | a feed scrolls | `swish` per flick |
| `drop` | items fall into place | `plop` per item |
| `float` | hearts, z's or bubbles float up | a quiet `bubble` |

Idle loops (blinks, bobbing, glows) stay silent. A mix guard keeps at most 3 cues playing at once (the quietest drops),
keeps `hum` and fills at volume 0.5 or less under the voice, and halves ticks while a `stamp` or `success` plays.
Motion cues anchor to the caption before them, so they follow a re-recorded voice.

A **new component** needs its entry: `"type": [{"kind", "el", "when": lambda s, L: (start, end[, x])}]` with the
template's own formula (`[]` when nothing moves). `tests/test_scenes.py` fails without one, and `build.py` warns
`sfx: <scene> <kind> has no sound (run scripts/sfx_from_beats.py epNN --write)` for a silent motion (not for locked
episodes). The motion sounds are synthesized by `python3 scripts/make_sfx.py` (standard library only, fixed seed, no
samples); `tests/test_sfx.py` checks their lengths match `build.SFX_DURATION`.

Bucket files are deleted by the daily cleanup workflow 3 days after the **last scheduled post** of an episode
(`delete_after` in `episodes/epNN/published.json`), never 3 days after approval.
