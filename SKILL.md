---
name: agent-rewind
description: Use when asked for a year-end "rewind/wrapped" of the user's coding agents. One command scans logs, builds an animated page and mp4 with music.
---

# agent-rewind

Spotify-Wrapped for coding agents. Reads local logs (Claude Code, Codex, Hermes), writes a ~60 s animated recap
(interactive HTML with music + frame-exact mp4 + poster + GIF + share text). Everything runs locally; only aggregates end up in the output.

## Do this (one prompt = these steps)

1. Locate the tool. If this skill folder contains `rewind.py`, use it. Otherwise:
   `git clone --depth 1 https://github.com/tcsenpai/agent-rewind ~/.agent-rewind` and use that.
2. Run it (stdlib only, no installs):
   ```bash
   python3 rewind.py --out ./agent-rewind-2026 --vertical
   ```
   Useful flags: `--year N`, `--no-video` (HTML only, no Chrome/ffmpeg needed), `--claude-root PATH` (another machine / synced copy,
   repeatable), `--theme "Day job=client-name|work-repo"` (public label for a project; repeatable), `--asked "harmless thing I asked"`
   (repeatable; shown in the video), `--music "Reformat"` (or `--music-file f.mp3 --music-bpm 124 --music-credit "..."`),
   `--repo github.com/you/agent-rewind` (link in the outro), `--workers 4`.
3. **Read `PRIVACY.txt` in the output dir.** If it says FAILED, the page contains your username/hostname/a project name:
   fix with `--theme` / `--asked` / `--allow WORD` and rerun. Never hand over a failed result as shareable.
4. Show the user the files (`combo.html`, the mp4, `poster.jpg`, `preview.gif`, `SHARE.md`) and the archetype line. Say plainly that the
   music was chosen by tempo analysis and nobody listened to it.
5. Publishing (GitHub Pages, daily.dev, social) is an external write: **ask first**, never auto-publish.
   A good hosting recipe: push `combo.html` + mp4 + poster to a repo's Pages, then share the link.

## Rules

- **Privacy:** never add project folder names, prompts, session titles or paths to `--theme` labels or `--asked`. Only aggregates are embedded;
  full bash command lines never are (first word, allow-listed). Re-run the privacy check after every change.
- **Music:** Kevin MacLeod tracks (CC BY 4.0); attribution is rendered in the outro by the tool: do not remove it. Do not swap in commercial music.
- **Honest numbers:** "prompts" = plain-text user messages (may include injected automation text); Claude Code "turns"/"tool calls"
  include subagents; costs are estimates; "scale check" comparisons (War and Peace, Wikipedia) are approximate. Multi-machine users with synced
  transcripts: pass both roots, identical relative paths are counted once.
- **Flatpak Chrome** leaks one dir per instance in `/run/user/$UID/.flatpak`; on a small tmpfs it can fill and break the shell. Prefer native
  Chromium; if the shell shows "No space left on device", delete dir ids not listed by `flatpak ps`.
- No Chrome or ffmpeg? Use `--no-video`; the HTML already plays with music and can be screen-recorded.

## Layout

`rewind.py` (orchestrator) → `scripts/scan_*.py` (normalized stats) → `scripts/fetch_music.py` → `scripts/build.py`
(anonymize, archetype, HTML with embedded audio) → `scripts/render.py` (headless Chrome + ffmpeg). Scenes: `assets/scenes.js`
(`comboScenes`, timing in bars so cuts land on the beat). `hermesScenes` / `agentsScenes` are longer cuts tuned for the author's stack.

## Extend

New agent = a `scripts/scan_<agent>.py` that writes the normalized fields (sessions, turns, tool_calls, tokens_in/out, cache_read,
tools, models, days, hours) + a few lines in `build.py` and `detect()` in `rewind.py`. New language = translate the strings in `assets/scenes.js`.
