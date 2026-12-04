# Dev Dad Diary

Short vertical videos about building apps while raising a baby. This repo turns a script file into a finished
video, sends it to Telegram for review, and posts it to Facebook, Instagram and TikTok when approved.
YouTube is uploaded by hand.

```
episodes/epNN/episode.json  --push-->  build workflow  -->  Telegram: video + review text
                                                                    |
              reply "approve epNN" (or "now", a time, a batch)  <---+
                                                                    v
                   poll workflow (every ~10 min) --> publish workflow --> Supabase bucket --> Buffer --> FB / IG / TikTok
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
| `approve epNN now` | Posts immediately (Buffer `shareNow`). |
| `approve epNN YYYY-MM-DD HH:mm` | Posts at that **Manila time** on all three platforms. Past times are refused with a reply. |
| `approve epNN epMM ...` | Batch: each episode takes the next free slots, so they stagger one per platform per day. Send a batch as one message. A time or `now` is not allowed with a batch. |
| `reject epNN: note` | Opens a GitHub issue titled `Rejected: epNN` carrying the note. |

The review message that arrives with each build shows the exact text per platform, the recommended times it would
use, the YouTube title and description, any warnings, and these formats. The confirmation after publishing lists
platform and local time per post. An explicit time or `now` is always honored: if it breaks a rule (a second post
on the same day, a weekend) the confirmation adds a one-line note, for example `Note: 2nd Instagram post on Fri Dec 4.`

## Schedule

`schedule.json` is read at publish time:

```json
{"timezone": "Asia/Manila", "slots": {"facebook": "08:00", "instagram": "12:00", "tiktok": "20:00"},
 "max_per_platform_per_day": 1, "skip_weekends": true}
```

These rules only drive **recommended** times: the next free slot per platform, later than now, not on a skipped
weekend, with fewer than `max_per_platform_per_day` posts already on that local day. Booked posts live in
`state/schedule.json` (written by the publish workflow, committed to the repo), so a batch or a later episode
staggers correctly. Times in state files are UTC; messages show the `timezone` above.

## `episodes/epNN/episode.json`

An episode is 1 to 10 scenes, in any order, each one of eight types (`hook`, `day`, `app`, `cta`, `list`, `quote`,
`compare`, `stat`). A typical film opens with a `hook` and closes with a `cta`. `build.py` checks every scene's shape
before paying for any voice, and the error names the scene and the field, for example
`scene list (list): items[0].text is 31 characters, the limit is 30 (it would overflow the frame)`.

Top level:

| Field | Required | Meaning |
| --- | --- | --- |
| `number` | yes | Integer episode number. |
| `title` | yes | Used as the post text when there is no `caption` or `posts` block, and as the default YouTube title. |
| `music` | yes | `{"file": "music/lofi-bed.mp3", "volume": 0.09, "fadeIn": 0.6, "fadeOut": 1.5}`; file is under `template/assets/`. |
| `scenes` | yes | 1 to 10 scenes of the types below. |
| `sfx` | yes | `[[name, time, volume], ...]`. Names: `whoosh key pop tick success ding page scribble scribble-short`. `time` is absolute seconds or an anchor (below). Use `[]` for none. |
| `duration` | explicit timing only | Film length in seconds. |
| `caption` | no | One post text for every platform. Falls back to `title`. |
| `posts` | no | Per-platform post text, see below. |
| `thumbnail` | no | `{"headline", "command", "cards", "note"}`, all optional: headline (same `*teal*` / `_italic_` markup; defaults to the first scene headline, then the title), a terminal line, up to 3 `[label, value]` cards, a ✓ note. Rendered to `out/epNN-thumbnail.jpg` and burned into frame 0 of the mp4, so TikTok and Instagram (which default the cover to frame 0) show it. Upload the jpg to YouTube Studio for the Short. |
| `voiceTakes` | no | `"single"` (channel default): the whole script is voiced in **one** ElevenLabs request and cut into scenes halfway through the pauses, so tone and pace carry across scenes. `"scene"`: one request per scene (the old behavior). |
| `voiceFile` | no | Your own recording, e.g. `"my-take.mp3"` next to `episode.json`. It replaces ElevenLabs voicing: the build aligns it to the script with ElevenLabs forced alignment, then cuts it per scene. Tags in the script are skipped when aligning. |
| `voiceModel` | no | `"eleven_multilingual_v2"` (default), `"eleven_v3"` or `"eleven_v4"`. Only `eleven_v3` and `eleven_v4` read **audio tags** such as `[excited]`, `[laughs]`, `[warmly]` or `[Quick, light, playful pace]` as delivery directions; other models would say them aloud, so the build refuses tags without it. A tagged caption must be `{"say": "[excited] text", "show": "text"}`. |
| `voiceSettings` | no | Delivery for every take. With `eleven_multilingual_v2`: any of `{"speed": 0.7–1.2, "stability": 0–1, "similarity": 0–1, "style": 0–1}` (lower stability and higher style sound livelier, speed above 1 talks faster). With `eleven_v4`: `{"stability": 0–1, "similarity": 0–1}`; set pace and emotion with audio tags. With `eleven_v3`: only `{"stability": 0, 0.5 or 1}` (creative, natural, robust). Left out, the channel defaults apply. Changing the model or settings re-voices the episode. |
| `locked` | no | `true` marks a published episode: `build.py` and the build workflow refuse to rebuild it. Set it to `false` to rebuild on purpose. |

Every scene has `id` (unique, lowercase, `[a-z][a-z0-9]*`, names the voice file), `type`, `captions`, plus the
fields of its type. Timing is **explicit or derived**, one per episode, never mixed:

- **Explicit** (ep01): each scene has `"start"` and `"voice": {"start", "text"}`, captions are
  `[start, end, "text"]`, and the episode has `duration`. `voice.text` is what ElevenLabs speaks.
- **Derived** (new episodes): scenes have no `start` and no `voice`; captions are `"text"` or
  `{"say": "spoken", "show": "on screen"}`. The spoken captions, joined, are the script. Scene starts, caption times
  and `duration` come from the ElevenLabs character timestamps of each take. Keep each caption to about 40 characters:
  the caption pill is one line.

Headline markup: `*words*` renders teal, `_words_` renders as a serif italic accent.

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
| `place` | `"card"` (default): a 900x900 rounded card in the content area, so leave that area of the scene light. `"full"`: covers the whole frame. |
| `from` | Seconds into the file to start from (default 0). |

Where clips come from:

- **OpenMotion** (macOS arm64 or Windows 11 only, so it never runs in CI): make the shot in the local Studio, export
  MP4 at 1080x1080 for `card` or 1080x1920 for `full`, keep it a few seconds, and commit it to `episodes/epNN/clips/`.
- **HyperFrames** (the engine this repo already renders with): build a catalog block or a small composition in its own
  folder, render it with `npx hyperframes@0.10.10 render <folder> --output episodes/epNN/clips/name.mp4`, and commit
  the mp4.

Pushing a new or changed file in `clips/` rebuilds that episode, the same as editing `episode.json`.

### Scene types

All eight fit 1080x1920 with the same fonts, colors and caption pills. Text limits keep a line from overflowing.

#### `hook`: headline plus a typed terminal line

| Field | Meaning |
| --- | --- |
| `headline` | Big headline. |
| `command` | The line typed into the terminal. |
| `termAt`, `typeAt` | Beats: terminal appears, typing starts. |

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
on audio tag overuse and on films over 60 seconds.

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

Secrets live in GitHub Actions (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `BUFFER_API_KEY`, `SUPABASE_URL`,
`SUPABASE_SERVICE_KEY`, `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`). For local runs copy `.env.example` to the
gitignored `.env` and fill it in. Never commit or print a value.

Sound effects and the music bed were generated with `template-src/ddd-ep01/scripts/gen_audio.py`. The
`earshot` tool is installed from GitHub only, never from PyPI: `pip install -r requirements-sfx.txt`.

Bucket files are deleted by the daily cleanup workflow 3 days after the **last scheduled post** of an episode
(`delete_after` in `episodes/epNN/published.json`), never 3 days after approval.
