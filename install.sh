#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "$(realpath "$0")")" && pwd)"

mkdir -p ~/.claude/skills ~/.claude/hooks
for d in "$repo"/skills/*/; do
  ln -sfn "$d" ~/.claude/skills/"$(basename "$d")"
done

ln -sfn "$repo"/global/CLAUDE.md ~/.claude/CLAUDE.md
ln -sfn "$repo"/hooks/guard-main.py ~/.claude/hooks/guard-main.py
ln -sfn "$repo"/hooks/check-public-post.py ~/.claude/hooks/check-public-post.py

if [ ! -f "$repo"/hooks/private-patterns.txt ]; then
  echo "Copy hooks/private-patterns.example.txt to hooks/private-patterns.txt and fill in your own patterns."
fi
