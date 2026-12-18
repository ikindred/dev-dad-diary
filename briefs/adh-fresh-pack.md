# AI Dad Hacks: fresh pack (queue rows F1 to F3)

Kindred approved these on 2026-12-18, after ep127 felt like a compilation of older videos. Each one must be a hack the
channel has never shown: no recap, no callbacks to past episodes. Every gate still applies (official docs, separate
review, fresh components, tests, `--dry`, frames). Narration is balanced ~50/50 Taglish. All three work on the Free plan.

## F1: "Marunong na mag-Tagalog si Claude" (parent teamwork)
- **Hook:** bold claim. Open on Tagalog words landing in the Claude input box.
- **Story:** Kyra on one arm, Papa taps the mic and rambles tomorrow's errands in Tagalog. Claude returns a sorted
  to-do list: who, when, what to bring.
- **Takeaways:** (1) Settings > Voice and dictation > Language under Dictation > Tagalog (first use asks for it).
  (2) The mic is dictation (speech becomes text, Claude replies in text); voice mode is the one that talks back, and it
  also lists Tagalog. (3) Read the text before you send: every language except English is in beta.
- **On screen:** the dictated lines are in Tagalog. That is the point of the episode.
- **Prompt (say it in Tagalog):** "Ayusin mo 'to as to-do list para bukas: bibili ng diapers sa umaga, tatawag sa pedia para
  sa schedule, si misis ang magpapa-laundry, may client call ako ng alas-dos. Hatiin mo: ako at si misis."
- **Where it works:** Claude for iOS and Android, all plans including Free. Update the app first.
- **Confirm on build day:** the docs do NOT say mixed Taglish works in one dictation. Don't claim it. Don't claim
  accuracy. Claude only, unless ChatGPT's own docs confirm the same.
- **Sources:** support.claude.com/en/articles/10065434-use-dictation-on-claude-mobile ·
  support.claude.com/en/articles/11101966-use-voice-mode · claude.com/resources/articles/talk-instead-of-type

## F2: "Hindi na ako nagta-type sa client" (work-from-home parent)
- **Hook:** "watch this" cold open. A client reply writes itself on the laptop while both of Papa's eyes are on Kyra.
- **Story:** one hand on Kyra, one finger holding a key. He clicks the reply box, holds the shortcut, talks, lets go; the
  cleaned-up text is in the box. He reads it, then presses send himself.
- **Takeaways:** (1) Turn on quick write in the Claude desktop app's settings. (2) Two shortcuts: one types what you
  said, cleaned up; the other asks Claude to draft or edit selected text. (3) It listens only while you hold the key,
  and it doesn't work in terminals or password fields.
- **Good demo line:** say a time, then correct yourself; only the corrected time is typed. Write an original line.
- **Where it works:** Claude desktop app on Mac, Windows and Linux; beta; Free, Pro, Max, Ultra; not Team or Enterprise yet.
- **Confirm on build day, from support.claude.com only:** exact settings path and default keys. Press reports say
  Settings > Desktop app > Quick write > Dictate anywhere, holding Right Command (Mac) or Right Ctrl, macOS 14 or later.
- This one needs a laptop, so it is an approved exception to the "from a phone" rule. Sample client name only.
- **Sources:** claude.com/resources/articles/talk-instead-of-type, plus the quick write help article (find it).

## F3: "Scam ba 'to?" (home logistics; Christmas season, so ship before 2026-12-25)
- **Hook:** question to the viewer, over an invented text: "Your parcel is on hold. Pay the fee here."
- **Story:** holiday parcels everywhere, sleepy parents tap fast. Papa screenshots the text instead of tapping, sends it
  to Claude, gets the red flags explained, then checks in the courier's own app.
- **Takeaways:** (1) Screenshot, never tap the link. (2) Ask for red flags and how to verify, not a yes or no.
  (3) Verify in the official app or a number you looked up yourself. Lost money or details: call 1326, the National
  Anti-Scam Hotline. Only received it: report through eReport in the eGovPH app.
- **Prompt:** "I got this text. List the red flags you see and explain each one. Don't tell me it's safe. Tell me how to
  verify it through official channels, without using any link or number in the message."
- **Hard line:** Claude can be wrong, so it never "confirms" a text is safe or a scam. Say this out loud in the narration.
- **Screen safety:** invented sender and an obviously fake, non-working link; no real courier, bank or logo. Tell viewers to cover
  names, account numbers and codes before they upload.
- **Where it works:** photo upload in the Claude app, Free plan (same as ep112). Re-check; say "or ChatGPT" only if confirmed.
- **Confirm on build day:** 1326 and eReport on a government page (cicc.gov.ph, dict.gov.ph or pna.gov.ph).
- **Leads:** pna.gov.ph/articles/1228318 · mb.com.ph/2025/11/17/be-vigilant-filipinos-warned-against-12-major-holiday-scams
