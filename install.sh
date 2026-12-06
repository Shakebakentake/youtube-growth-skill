#!/usr/bin/env bash
# Installs the youtube-growth skill for Claude Code and/or Codex.
#   ./install.sh            install for both (user level)
#   ./install.sh claude     Claude Code only
#   ./install.sh codex      Codex only
#   ./install.sh project    into the current project (.claude/skills and .agents/skills)
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)/youtube-growth"
[ -f "$SRC/SKILL.md" ] || { echo "Cannot find youtube-growth/SKILL.md next to install.sh" >&2; exit 1; }

install_to() {
  mkdir -p "$1"
  rm -rf "$1/youtube-growth"
  cp -R "$SRC" "$1/youtube-growth"
  echo "installed -> $1/youtube-growth"
}

case "${1:-all}" in
  claude)  install_to "$HOME/.claude/skills" ;;
  codex)   install_to "$HOME/.codex/skills"; install_to "$HOME/.agents/skills" ;;
  project) install_to "$PWD/.claude/skills"; install_to "$PWD/.agents/skills" ;;
  all)     install_to "$HOME/.claude/skills"; install_to "$HOME/.codex/skills"; install_to "$HOME/.agents/skills" ;;
  *) echo "usage: ./install.sh [all|claude|codex|project]" >&2; exit 1 ;;
esac

echo "Done. Restart Claude Code / Codex, then ask: \"what's trending on YouTube in my niche?\""
