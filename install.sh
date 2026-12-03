#!/usr/bin/env bash
# Install the handoff and project-init skills into Claude Code's personal skills folder.
# Usage: ./install.sh [--copy]
#   default  symlink each skill, so `git pull` in this repository updates it
#   --copy   copy the skill folders instead
# Set CLAUDE_SKILLS_DIR to install somewhere other than ~/.claude/skills.
set -euo pipefail

mode=link
if [[ "${1:-}" == "--copy" ]]; then mode=copy; elif [[ -n "${1:-}" ]]; then
  echo "usage: $0 [--copy]" >&2; exit 2
fi

src="$(cd "$(dirname "$0")" && pwd)/skills"
dest="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
# Backups go beside the skills folder, not inside it: Claude would load a copy inside it as a
# second skill.
backups="$(dirname "$dest")/skills-backup"
mkdir -p "$dest"

for name in handoff project-init; do
  target="$dest/$name"
  if [[ -L "$target" ]]; then
    rm "$target"                       # an old symlink: replace it
  elif [[ -e "$target" ]]; then
    mkdir -p "$backups"
    backup="$backups/$name-$(date +%Y%m%d-%H%M%S)"
    mv "$target" "$backup"
    echo "kept your existing $name as $backup"
  fi
  if [[ "$mode" == link ]]; then ln -s "$src/$name" "$target"; else cp -R "$src/$name" "$target"; fi
  echo "installed $name -> $target ($mode)"
done

cat <<MSG

Next:
  1. Add snippets/CLAUDE-global.md to ~/.claude/CLAUDE.md so every session follows the convention.
  2. Start a new Claude Code session, then run /project-init in a project folder.
MSG
