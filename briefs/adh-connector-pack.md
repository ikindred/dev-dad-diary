# AI Dad Hacks: "Claude + another app" pack (queue rows C1 to C5)

Why: ep116 (Claude writes, ElevenLabs voices it, through the connector) got the most TikTok likes. Same format: open on
the finished result (sound, playlist, design, file), reveal that one chat made it, show the one-time connect step,
the one prompt, and then the catch (plan, credits, Premium). Every row still goes through every gate: official docs, separate
review, fresh components, `--dry`, frames.

Notes from the 2026-12-13 research, to re-check on build day:
- **C1 ElevenLabs music:** the ElevenLabs connector in Claude's directory is a restricted version without music, image or
  video. The full set needs the custom connector `https://api.elevenlabs.io/v1/mcp` (Settings > Connectors > Add custom
  connector). It uses ElevenLabs credits. No real voice clone of Kyra, and lyrics must be original.
- **C2 Spotify:** a directory connector (create_playlist, search, play). Tech press says it works on Claude Free/Pro/Max.
  Vibe-to-playlist needs Spotify Premium. Avoid claiming lullaby effects on sleep.
- **C3 Canva:** a directory connector (search, create, autofill, export). Check which Claude plans can use remote connectors today.
- **C4 Skills / file creation:** Anthropic's built-in skills make Excel, Word, PowerPoint and PDF. Available on Free and up with
  Settings > Capabilities > Code execution and file creation turned on. Use invented sample receipts on screen.
- **C5 Notion:** a directory connector. Show a page Claude created, with placeholder data only.
