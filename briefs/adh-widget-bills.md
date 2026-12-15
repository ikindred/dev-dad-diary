# Queue B1 — Claude custom Home Screen widget: "Bayarin" bills board (Kindred's pick, 2026-12-16)

Lane: **money & budget** (household bills; not baby spending, so no overlap with ep103). Claude-only feature:
narration names Claude only, no "or ChatGPT". Paid plan needed (queue exception): say "Claude Pro and up" out loud.

**Why it's deep:** it's a starter explainer for a brand-new Claude feature (custom Home Screen widgets, beta since
2026-12-14): what a widget is, how to make one from one prompt, how to change it, how to put it on the phone, and
the honest limits.

**Takeaways (target):** 1) Claude builds a Home Screen widget from one chat message, and you change it by asking.
2) iPhone steps: hold Home Screen → Edit → Add Widget → Claude → Widgets → Add Widget → Choose. 3) Beta on Pro, Max,
Ultra; iOS 26.4+ or Android 12+; refreshes every 15–60 min; uses your Claude usage; it can't send notifications.

**Hook:** bold number ("Eleven bills. Every month."). If either of the last two episodes used bold number, use
question to the viewer ("How many bills do you pay every month?").

**Not Tiny Toes:** no feed, diaper or baby logging in this widget (Kindred's rule).

## The widget
New parents are too tired to remember 11 due dates. One widget shows them all, sorted by what's due next:
- Each bill: name, days left ("Meralco · 3 days"), and a tag: **Manual** or **Auto-debit**.
- Late bills move to the top in red with a "late" mark (not color alone).
- Manual bills: a **Paid** button; the bill shows as paid and comes back next month.
- Auto-debit bills (car loan, amortization, subscriptions): no button, just "check balance" two days before.
- Header like "3 due this week".
- No amounts, banks, card or account numbers anywhere (widget, video, caption).

**Honest framing:** widgets can't ring or send notifications. The pitch is that it's always on the Home Screen, so
you see it every time you unlock. For a push alert, the Reminders app. Say this in the narration.

## Where it works (official page, checked 2026-12-16)
Source: https://claude.com/resources/articles/make-widgets
- Beta on Pro, Max and Ultra plans; update the Claude app first.
- iOS 26.4 or later (iPhone, iPad) or Android 12 or later.
- Made by asking Claude in a chat (what it shows, how it looks); you can ask Claude to change it later.
- iPhone: touch and hold the Home Screen → Edit → Add Widget → Claude → swipe to Widgets → Add Widget → Choose.
- Updates while the app is closed, usually every 15 to 60 minutes; pauses if the app isn't opened for 7 days.
- Making widgets counts toward usage limits.
- Most health and finance connectors aren't supported (so due dates are typed in, not read from a bank).
- Beta: may not be right on the first try; widgets can't be shared yet.

**For the separate reviewer:**
1. **Paid button tap on iPhone.** Kindred has seen other users tap buttons in Claude widgets. Find it in the official
   Claude Help Center widget article (iOS). If no official source says it, keep the button in the prompt but show the
   tap on screen as "tap Paid" only if the Help Center or announcement supports it; otherwise say bills roll to next
   month after the due date.
2. **Android add steps** (press: tap the widget card in the chat → pick a size → Add to home screen). Use only if the
   Android Help Center article confirms; else say "on Android, follow the steps in the Claude app".
3. "Can't send notifications" is not on the official page: phrase it as "it's a widget, not an alarm" and point to
   Reminders, unless the Help Center says otherwise.

## Prompt (caption `Prompt:` and on-screen; keep it short enough for the caption rule)
```
Make me a Home Screen widget for our monthly bills: condo rent (5th, manual), amortization (10th, auto-debit),
car loan (15th, auto-debit), internet (18th), Meralco (20th), water (22nd), two credit cards (25th, 28th), and
subscriptions (auto-debit). Sort by what's due next with days left, late ones on top in red. Manual bills get a
Paid button that resets next month. No amounts.
```
If the caption runs over 280 characters, put the full bill list in the pinned comment and keep the first sentence
plus "list your bills with due day and manual or auto-debit" in the caption.

## Scenes (proposed fresh components; check README "Fresh components" before locking)
```
number   billpile     "11" slams in, bill envelopes rain down (Rent, Meralco, Water, Card…) · Clawd buried
tired    duedaze      Night, calendar with 11 red circles blurring · "When was that due again?" · Clawd dizzy
ask      billprompt   Chat bubble types the list: name · due day · manual / auto-debit · Clawd type
build    boardbuild   Rows drop into a widget card sorted by days left; "late" row slides to top in red · "Change it?" chip → text grows · Clawd tinker
place    pinhome      Thumb path: hold → Edit → Add Widget → Claude → Choose; widget lands on page 1 · Clawd follow
use      paidtap      Thumb taps "Paid" on Meralco → row greys out "Next: Jan 20" · Clawd cheer
catch    nonotif      Bell with a line through it + "Always on your Home Screen" card · Pro+, iOS 26.4 / Android 12, beta · Clawd shrug
cta      outro        "How many bills do you pay every month?" · Follow the diary · Clawd wave
```

## Narration draft (English-leading Taglish ~80/20; numbers in English words; tune to fit ~1,100 chars)
```
Eleven bills. Every month.
Condo rent, amortization, car loan, Meralco, water, internet, two credit cards, plus subscriptions.
New parents kami. No energy left to remember every due date.
So I asked Claude to build me a Home Screen widget.
In the Claude app, I just listed each bill, the due date, and if it's auto-debit or manual.
[chuckles] A few moments later, may board na. Sorted by what's due next. Late bills go to the top, in red.
Want it different? Just tell Claude. Bigger text, hide the subscriptions, whatever you need.
On iPhone: hold the Home Screen, Edit, Add Widget, Claude, then Choose. Done.
Paid the Meralco? Tap Paid. It comes back next month.
One catch: it's a widget, not an alarm. Pero it's on my Home Screen, so I see it every time I unlock.
It's in beta, on Claude Pro and up, iOS twenty-six point four or Android twelve and later.
And never put card numbers in the prompt. Due dates lang.
How many bills do you pay every month? Comment below.
And follow the diary.
```

## Guardrails
- No real amounts, banks, card or account numbers on screen; doodle placeholders only.
- Meralco / subscriptions in words only, no logos. Doodle phone, no real iOS UI or Apple logos.
- No financial advice: it's a reminder board, not a budgeting tool.
