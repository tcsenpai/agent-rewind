# Changelog

## 1.0.0 — 2026-12-26

First public release. A year-end gift for the community.

- `rewind.py`: one command from logs to video (detect agents → scan → music → build → privacy check → render → share kit).
- Scanners: Claude Code (multi-root, synced copies counted once), Codex CLI, Hermes Agent.
- ~60 s "combo" cut: terminal open/close, year-as-heartbeat EKG, scale checks, archetype card, records, cuts timed in bars to the music.
- Royalty-free music (Kevin MacLeod, CC BY 4.0) with pre-measured BPM / first beat, automatic credit in the outro; bring-your-own track supported.
- Privacy: aggregates only, allow-listed tools and shell words, `--theme` labels, self-check of the output for username / hostname / project names → `PRIVACY.txt`.
- Renderer: headless Chrome over a built-in stdlib WebSocket client + ffmpeg, frame-exact, parallel workers, 9:16 cut, poster, preview GIF, `SHARE.md`.
- Install: `install.sh`, `npx skills add tcsenpai/agent-rewind`, or ask your agent (root `SKILL.md`).
- Landing page + gallery on GitHub Pages.

Known limits: no listening test of the music picks; vertical cut is letterboxed, not reflowed; longer Hermes/all-agents cuts (`hermesScenes`, `agentsScenes`) are tuned for the author's stack.
