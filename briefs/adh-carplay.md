# AI Dad Hacks: Claude + CarPlay, work in traffic (queue row F4)

Kindred's pick (2026-12-19), slotted for the 2026-12-20 EVENING run. He redirected the topic on 2026-12-20: it is about
**work, projects and a client concern**, not Christmas things. The season only explains the heavy traffic. The grocery list
is a short second beat. Lane: work-from-home parent. Every gate still applies (official docs, separate review, fresh
components, tests, `--dry`, frames). Keep the script's wording unless the review or a check needs a fix.

- **Title:** "AI Dad Hack #N: Stuck in traffic, still working: Claude on CarPlay handled the client concern"
- **Thumbnail:** headline `Stuck? *Still working.*`, note `Claude + CarPlay, Pro and up`
- **Hook:** bold claim (ep130 was result first, ep131 "watch this").
- **Story:** Papa is out on errands, alone in the car, stuck in holiday-season traffic with a client waiting. He talks the
  concern through with Claude, has it make a one-page doc, checks his grocery list, then reviews the doc once parked.
- **Why it's deep:** real client work on a surface most parents haven't tried, plus a new feature (giving Claude tasks by
  voice, beta). Checkable payoff: the doc is in the same chat. New versus ep105 and ep126 (voice mode at home, no tasks).
- **Takeaways:** (1) Open Claude on the CarPlay screen while parked, and ask for short answers, one question at a time.
  (2) In voice mode, Claude can make a document while you keep talking (Pro, Max, Ultra, Team). (3) Never hold the phone,
  red light included; open and review the doc only once parked, before anything goes to the client.

## Script (about 50/50 Taglish; one line = one caption)

| Scene | say | show |
| --- | --- | --- |
| hook | Stuck sa holiday traffic. May client na naghihintay. Pero tuloy ang trabaho ko, walang type. | Stuck sa traffic. *Still working.* |
| hook | Kausap ko si Claude, sa CarPlay ng kotse. | Claude + *CarPlay* |
| setup | Kailangan mo ng iPhone, updated na Claude app, at kotse na may CarPlay. | iPhone + Claude app + *CarPlay* |
| setup | Android users: sa ngayon, wala pa ang Claude sa Android Auto. | Android Auto? *Wala pa sa ngayon.* |
| setup | Habang naka-park pa, i-tap ang Claude sa car screen. Saka ka umandar. | *While parked:* tap Claude |
| ask | Sabi ko: I'm driving, so keep answers short. Ask me one question at a time. | "Keep answers short. *One question at a time.*" |
| ask | Ang concern ng client: mabagal daw ang report page. Pinag-usapan namin kung ano ang unang iche-check. | Client: *"The report page is slow."* |
| doc | Then I said: make a one-page doc, with an action plan and a draft reply. | "Make a *one-page doc.*" |
| doc | Habang ginagawa niya, tuloy ang usapan. Claude Pro and up ang kailangan dito. | Keep talking · *Pro and up, beta* |
| grocery | Naka-connect ang Google Docs ko, kaya sabi ko: check my grocery list, and read it to me. | "Check my *grocery list.*" |
| rules | Isang rule: never hold the phone, kahit red light. Bawal 'yan sa Anti-Distracted Driving Act. | *Never hold the phone.* Kahit red light. |
| parked | Pag naka-park na, open the same chat. Nandoon ang doc. Basahin muna, bago i-send sa client. | *Parked?* Review, then send |
| parked | Kaya pag-uwi, kay Kyra na ang oras ko. | Pag-uwi, *Kyra time.* |
| cta | Prompt is in the caption. | Prompt is in the caption. |
| cta | Comment: anong trabaho ang gusto mong matapos habang nasa traffic? | *Comment: what would you finish in traffic?* |
| cta | And follow the diary. | *Follow the diary.* |

## Post caption

```
Stuck in traffic with a client waiting. I talked it through with Claude on CarPlay, it made the doc, and I reviewed it once parked. iPhone, a car with CarPlay, Claude Pro and up. Never hold your phone while driving.

Prompt:
"I'm driving, so keep answers short. Ask me one question at a time. My client says the report page is slow. Help me decide what to check first, then make a one-page doc with an action plan and a draft reply. After that, check my grocery list in Google Docs and read it to me."

#devdaddiaryph
```

## Scenes (proposed fresh types; check the README owners table)

- `cpjam`: doodle traffic jam at dusk, clock running, "Client: any update?" bubble waiting, "0 typed" counter.
- `cpdash`: original doodle dashboard; chips (iPhone, Claude app, CarPlay), then a greyed "Android Auto: not yet" chip, a big "P" lit, Claude tile tapped.
- `cpask`: voice wave from the driver, prompt bubbles, Claude's one short question, a "What to check first" card.
- `cpdoc`: a doc page fills in (Action plan, Draft reply) while the voice wave keeps going.
- `cpgroc`: list card, items light up as they are read aloud (diapers, rice, eggs, coffee: sample items).
- `cprules`: phone in hand crossed out at a red light.
- `cpparked`: gear moves to "P", phone shows the same chat and doc, "Reviewed" tick, then home to Kyra.
- `outro`. Sounds: soft horns, tile tap, voice hum, keys on the doc, list pops, parking click, chime.

## Screen rules

- No Apple, CarPlay, Google, car-brand or maps logos. Words only. The dashboard is an original doodle.
- Papa never touches or reads a screen while moving or at a red light. Taps and reading happen only with "P" lit.
- Invented client, no real names. Kyra is not in the car; she appears only at home. No Christmas decor or gift theme.

## Claims (checked 2026-12-20; the run re-checks)

| Claim | Source |
| --- | --- |
| You can talk to Claude in the car with CarPlay | https://claude.com/resources/articles/talk-instead-of-type |
| In voice mode Claude can make or update documents while you keep talking; it reports results; open the work in the same chat; beta; Pro, Max, Ultra, Team; CarPlay included; counts toward usage | https://claude.com/changelog/request-work-in-voice-mode |
| Voice mode can use connected tools, Google Docs named | https://support.claude.com/en/articles/11101966-use-voice-mode |
| Claude isn't in Android Auto as of 2026-12-20 (Kindred asked for this line) | Claude's voice mode page and changelog name CarPlay only; user report: https://github.com/anthropics/claude-code/issues/108936 |
| Phone use is barred even when temporarily stopped at a red light; hands-free is exempt if it doesn't block the line of sight | RA 10913, https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/2/70326 |

## Not confirmed on an official page

- **Connectors inside CarPlay specifically.** The help page confirms Google Docs in voice mode but doesn't name CarPlay for
  connectors. If the reviewer won't accept that, use this grocery line and drop Google Docs from the prompt: "Next, grocery.
  Sinabi ko ang mga bibilhin, then: read the list back to me." (show: "Read my *grocery list* back.")
- **Android Auto.** No official page states the absence outright. Re-check on build day. If the reviewer wants safer wording, use:
  "Android users: CarPlay pa lang ang nasa official page ng Claude sa ngayon." If support has launched, drop the line.
- Don't say: the iOS version (press says 26.4 or later), no wake word, no car control, that a task continues after voice
  mode ends, that Claude sends anything to the client, live traffic, that voice mode on an Android phone runs well beside Android Auto, mixed Taglish recognition, accuracy or speed.
- Kindred has not tested it in his own car yet. Don't write "tested".
