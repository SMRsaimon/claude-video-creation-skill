#!/usr/bin/env bash
# One-shot setup: install the skills for Claude Code, then build the studio.
# Usage: bash install.sh [studio_dir] [--system] [--no-model] [--tts] [--kenney ZIP] [--smoke] [--skills-dir DIR] [--no-skills]
#   default studio_dir: ~/video-creation   default skills dir: ~/.claude/skills
# Safe to run again. macOS: needs Homebrew. Windows: run inside WSL2 Ubuntu.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKDIR="$HOME/.claude/skills"; COPY=1; ARGS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --skills-dir) SKDIR="$2"; shift ;;
    --no-skills) COPY=0 ;;
    *) ARGS+=("$1") ;;
  esac
  shift
done
if [ $COPY = 1 ]; then
  mkdir -p "$SKDIR"
  cp -r "$ROOT"/skills/* "$SKDIR"/
  echo "skills installed in $SKDIR: $(ls "$ROOT/skills" | tr '\n' ' ')"
fi
exec bash "$ROOT/skills/studio-setup/scripts/install.sh" "${ARGS[@]+"${ARGS[@]}"}"
