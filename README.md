<div align="center">

# 🎬 agent-rewind

### Your year of coding agents, Wrapped-style.

One command turns your **Claude Code · Codex · Hermes** logs into a 60-second animated recap with royalty-free music.<br>
Local-only. Zero dependencies. Checks itself for leaks before you share.

[![skills.sh](https://img.shields.io/badge/skills.sh-npx%20skills%20add-8b7bff?style=for-the-badge)](https://skills.sh/tcsenpai/agent-rewind)
[![License: MIT](https://img.shields.io/badge/license-MIT-7cffb2?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-white?style=for-the-badge)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/python-stdlib%20only-ff6fb1?style=for-the-badge)](#how-it-works)

**[▶ Watch the demo & gallery](https://tcsenpai.github.io/agent-rewind/)** · **[Play the interactive version](https://tcsenpai.github.io/agent-rewind/agents-rewind-short.html)**

<img src="media/preview.gif" width="640" alt="agent-rewind preview">

</div>

---

## Make yours in 30 seconds

```bash
curl -fsSL https://raw.githubusercontent.com/tcsenpai/agent-rewind/main/install.sh | sh -s -- --run
```

or, with [skills.sh](https://skills.sh):

```bash
npx skills add tcsenpai/agent-rewind      # then tell your agent: "make my agent rewind"
```

or just ask your agent:

> Install the agent-rewind skill from github.com/tcsenpai/agent-rewind, make my 2026 rewind with a vertical cut, check the privacy report, and show me the result. Don't publish anything.

or by hand:

```bash
git clone --depth 1 https://github.com/tcsenpai/agent-rewind && cd agent-rewind
python3 rewind.py --vertical          # video + HTML
python3 rewind.py --no-video          # HTML only: no Chrome, no ffmpeg
```

You get a folder `agent-rewind-2026/`:

| File | What |
|---|---|
| `combo.html` | Interactive page, music embedded, works offline (click to play, space = pause, click bar = seek) |
| `agent-rewind-2026.mp4` | Frame-exact 1280×720 video with music |
| `…-vertical.mp4` | 1080×1920 cut for Shorts / Reels / TikTok (the 16:9 video centered over a blurred copy; not reflowed) |
| `poster.jpg`, `preview.gif` | Thumbnails for posts and READMEs |
| `SHARE.md` | A ready-to-paste post with your real totals |
| `PRIVACY.txt` | Result of the self-check (see below) |

## What's in the video

🫀 your year as a **heartbeat** (daily activity drawn as an EKG on the beat) · ⌨️ a **terminal** that types the title and the goodbye · 📚 **scale checks** (tokens as copies of *War and Peace*, cache reads as Wikipedias, marked ≈) · 🪪 your **archetype**, computed from your numbers · 🏆 records · 🎧 cuts timed in bars to the music.

**Archetypes**: The Night Shift Manager (most sessions are scheduled) · The Orchestrator (agents spawning agents) · The Shell Whisperer (half your tool calls are Bash) · The Pair Programmer (reads a little, edits a lot) · The Explorer. First rule that fires wins; rules live in [`scripts/build.py`](scripts/build.py).

## Privacy

Everything runs on your machine; there is no network call except downloading the music file.

- **Never embedded:** prompts, replies, file paths, session titles, project folder names, full shell commands.
- **Embedded:** counts (sessions, turns, tool calls, tokens), model families, language mix, hour/weekday shape, and labels/sentences *you* pass on the command line.
- **Self-check:** after building, the tool searches the page for your username, hostname and every project-folder word and writes `PRIVACY.txt`. If it says `FAILED`, don't share: map the project with `--theme "Day job=my-client|work-repo"` or pass `--allow WORD` if it is public.

```bash
python3 rewind.py --theme "Day job=acme|client" --theme "Side projects=lab|hobby" \
  --asked "Resuming a Pokémon save after a break" --repo github.com/you/agent-rewind
```

## Options

| Flag | |
|---|---|
| `--year N` | default: current year |
| `--no-video` / `--vertical` | skip the mp4 / add a 9:16 cut |
| `--claude-root PATH` | another machine or a synced copy of `~/.claude/projects` (repeatable; identical relative paths count once) |
| `--theme "Label=regex"` | public label for project folders (repeatable) |
| `--asked "text"` | a harmless thing you asked your agent, shown in the video (repeatable) |
| `--music "Reformat"` · `--music-file f.mp3 --music-bpm 124 --music-credit "…"` | pick another track or bring your own (cuts need the BPM) |
| `--workers N` | parallel browsers for rendering (default 4) |

## How it works

```
 ~/.claude  ~/.codex  ~/.hermes
      │         │         │          scripts/scan_*.py      normalized aggregates
      └─────────┴────┬────┘ ───────────────────────────────▶ (no prompts, no paths)
                     ▼
        scripts/fetch_music.py ──▶ royalty-free track + measured BPM / first beat
                     ▼
        scripts/build.py ──▶ anonymize · archetype · ONE html (scenes timed in bars, audio embedded)
                     ▼
        scripts/render.py ──▶ headless Chrome seek(t) + screenshot → ffmpeg → mp4   (stdlib WebSocket client)
```

Deterministic: same input, same video, regardless of machine speed. The whole thing is ~600 lines of readable Python plus one HTML/JS scene file ([`assets/scenes.js`](assets/scenes.js)).

## Supported agents

| Agent | Status |
|---|---|
| Claude Code | ✅ full |
| Codex CLI | ✅ sessions, prompts, tool calls |
| Hermes Agent | ✅ full |
| Gemini CLI · OpenCode · Pi · Cursor · … | 🧩 adapter wanted: one `scripts/scan_<agent>.py` file (see below) |

**Add an agent**: write `scripts/scan_<agent>.py` that emits the normalized fields (`sessions`, `turns`, `tool_calls`, `tokens_in/out`, `cache_read`, `tools`, `models`, `days`, `hours`), add it to `detect()` in `rewind.py` and a few lines in `build.py`. PRs welcome.

## Requirements

Python 3.8+. For the mp4: `ffmpeg` and any Chrome / Chromium / Edge / Brave. macOS and Linux. On a Flatpak Chrome, every instance leaves a dir in `/run/user/$UID/.flatpak`; render.py cleans up after itself, but a small tmpfs can still fill up if you crash mid-render (lower `--workers`).

## Credits & license

Code: [MIT](LICENSE). Music: Kevin MacLeod ([incompetech.com](https://incompetech.com)), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): *Digital Lemonade* (default), *Voxel Revolution*, *Reformat*. The credit is rendered in every video's outro: keep it. Track picks are by tempo analysis, nobody has "listened" for you: try `--music` and choose what you like.

Built by an agent and its human as a year-end gift to the community. ⭐ if it made you smile; share your rewind with **#AgentRewind**.
