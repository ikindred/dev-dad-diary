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

An episode is exactly four scenes, in this order: `hook`, `day`, `app`, `cta`. `build.py` checks the shape before
paying for any voice.

Top level:

| Field | Required | Meaning |
| --- | --- | --- |
| `number` | yes | Integer episode number. |
| `title` | yes | Used as the post text when there is no `caption` or `posts` block, and as the default YouTube title. |
| `music` | yes | `{"file": "music/lofi-bed.mp3", "volume": 0.09, "fadeIn": 0.6, "fadeOut": 1.5}`; file is under `template/assets/`. |
| `scenes` | yes | The four scenes below. |
| `sfx` | yes | `[[name, time, volume], ...]`. Names: `whoosh key pop tick success ding page scribble scribble-short`. `time` is absolute seconds or an anchor (below). Use `[]` for none. |
| `duration` | explicit timing only | Film length in seconds. |
| `caption` | no | One post text for every platform. Falls back to `title`. |
| `posts` | no | Per-platform post text, see below. |
| `locked` | no | `true` marks a published episode: `build.py` and the build workflow refuse to rebuild it. Set it to `false` to rebuild on purpose. |

Every scene has `id` (unique, lowercase, `[a-z][a-z0-9]*`, names the voice file), `type`, `captions`, plus the
fields of its type. Timing is **explicit or derived**, one per episode, never mixed:

- **Explicit** (ep01): each scene has `"start"` and `"voice": {"start", "text"}`, captions are
  `[start, end, "text"]`, and the episode has `duration`. `voice.text` is what ElevenLabs speaks.
- **Derived** (new episodes): scenes have no `start` and no `voice`; captions are `"text"` or
  `{"say": "spoken", "show": "on screen"}`. The spoken captions, joined, are the script. Scene starts, caption times
  and `duration` come from the ElevenLabs character timestamps of each take.

Scene types:

| Type | Fields |
| --- | --- |
| `hook` | `headline`, `command` (the typed git line), `termAt`, `typeAt` |
| `day` | `headline`, `lanes` (`[{name, sub, color, blocks: [[startHour, endHour]], at}]`), `sleep` (`{name, sub, text, at, textAt}`) |
| `app` | `headline`, `name`, `sub`, `buttons` (list of labels), `taps` (`[{button, label, time, at}]`), `parents` (`[[name, status]]`), `parentsAt`, `bubble` (`{text, at, strikeAt, dimAt}`) |
| `cta` | `headline`, `sub` (the handle), `small`, `subAt`, `smallAt` |

Headline markup: `*words*` renders teal, `_words_` renders as a serif italic accent.

**Anchors.** A beat (`at`, or any key ending in `At`) is seconds from its scene start, or `"c2"` / `"c2+0.35"` =
start of that scene's caption 2 plus seconds. An `sfx` time is absolute seconds, or `"day"` / `"day-0.15"` /
`"day.c0+0.15"` = that scene's start, or its caption 0, plus seconds.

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

## `briefs/`

`briefs/epNN.md` is the writing brief for an episode: **angle**, **language** (English or Taglish), **key lines**,
**caption rationale** (why each platform's text says what it says) and **notes**. It is the place for reasoning that
does not belong in `episode.json`. Briefs are never read by the automation.

## Running things

```bash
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
