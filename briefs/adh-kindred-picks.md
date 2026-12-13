# AI Dad Hacks: Kindred's own workflows (queue rows K1 to K3)

Kindred's picks from 2026-12-13, after he asked for deeper episodes. They're his real daily uses of Claude. Each one still goes
through every gate: official docs, a separate review, fresh components, tests, `--dry` and frames. Queued rows may
need a paid plan or setup; say so in the caption and the narration. The lane is written on each row.

## K1: Palengke run with voice mode (meals & grocery)
- **Story:** on the way to the palengke he asks Claude for the ingredients of a typical Filipino ulam, adds a few
  things, then at the stalls says each item as he picks it up ("kangkong, done", "dahon ng ampalaya, done").
  Claude keeps track of what's done and what's still missing, so nothing is forgotten.
- **Research:** voice mode on mobile (plans, limits, languages, whether it keeps going with the screen off or while
  you switch apps), and that the conversation keeps the list as he goes. On-screen spoken words in English unless voice
  mode supports Tagalog (check). Food: no food-safety claims needed unless cooking appears.
- **Feature to teach:** voice mode as a hands-free running checklist.

## K2: Claude for client and dev work: skills, plugins, connectors (work-from-home parent)
- **Story:** a freelance dev dad with clients and Kyra on one arm. Research the Claude skills, plugins and connectors
  that make client work easier (proposals, specs, the inbox, code), pick the 2 or 3 that do the most, and show
  them doing one real task. Explain each Claude feature as it appears (what a skill is, what a plugin is, what a
  connector is).
- **Research:** official docs for skills, plugins and connectors: where to turn them on, which plans. No real client
  names or data on screen.

## K3: Claude on an Echo Dot with smart appliances (home logistics)
- **Story:** during chores or while holding Kyra, he talks to Claude through an Amazon Echo Dot and asks for
  appliance statuses or anything else, hands-free.
- **Research first:** find the open-source GitHub project Kindred means (an Alexa skill or bridge that calls Claude).
  Confirm from its README and official Amazon/Anthropic docs: what it needs (Alexa developer account, Anthropic API
  key and its costs, hosting), how smart appliances connect (Alexa smart home vs MCP), and that it works today. If it
  can't be confirmed to work, mark the row `blocked: <reason>` and don't make it.
- **Feature to teach:** Claude reached from other devices through the API, plus tool use for the home.
