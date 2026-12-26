#!/bin/sh
# agent-rewind installer: puts the tool in ~/.agent-rewind and links it as a skill for every agent it finds.
#   curl -fsSL https://raw.githubusercontent.com/tcsenpai/agent-rewind/main/install.sh | sh
#   curl -fsSL https://raw.githubusercontent.com/tcsenpai/agent-rewind/main/install.sh | sh -s -- --run     # install + make your rewind now
set -e
DEST="${AGENT_REWIND_HOME:-$HOME/.agent-rewind}"
REPO="https://github.com/tcsenpai/agent-rewind"
command -v python3 >/dev/null || { echo "python3 is required"; exit 1; }
if [ -d "$DEST/.git" ]; then git -C "$DEST" pull -q --ff-only && echo "updated $DEST"
else command -v git >/dev/null || { echo "git is required"; exit 1; }; git clone -q --depth 1 "$REPO" "$DEST" && echo "installed $DEST"; fi
link() { [ -d "$1" ] || return 0; mkdir -p "$1/$2" 2>/dev/null || return 0; rm -rf "$1/$2/agent-rewind"; ln -s "$DEST" "$1/$2/agent-rewind" && echo "  skill linked: $1/$2/agent-rewind"; }
[ -d "$HOME/.claude" ]  && { mkdir -p "$HOME/.claude/skills"; link "$HOME/.claude/skills" .; }
[ -d "$HOME/.agents" ]  && { mkdir -p "$HOME/.agents/skills"; link "$HOME/.agents/skills" .; }
[ -d "$HOME/.codex" ]   && { mkdir -p "$HOME/.codex/skills";  link "$HOME/.codex/skills" .; }
[ -d "$HOME/.hermes" ]  && { mkdir -p "$HOME/.hermes/skills/creative"; link "$HOME/.hermes/skills/creative" .; }
command -v ffmpeg >/dev/null || echo "note: ffmpeg not found (needed only for the mp4; the HTML works without it)"
echo
echo "Make your rewind:   python3 $DEST/rewind.py"
echo "Or tell your agent: \"make my agent rewind\""
if [ "$1" = "--run" ]; then exec python3 "$DEST/rewind.py"; fi
