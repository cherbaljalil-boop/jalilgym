#!/usr/bin/env bash
# Render the 7 cards. Needs OPENAI_API_KEY or GOOGLE_API_KEY (or .baoyu-skills/.env).
set -euo pipefail
cd "$(dirname "$0")"
GEN=../../.claude/skills/baoyu-image-gen/scripts/main.ts
# 1) cover first = style anchor
bun "$GEN" --promptfiles prompts/01-cover-gym-tips.md --image 01-cover-gym-tips.png --ar 4:5
# 2) remaining cards use the cover as reference for consistency
for f in prompts/0[2-7]-*.md; do
  n=$(basename "$f" .md)
  bun "$GEN" --promptfiles "$f" --image "$n.png" --ar 4:5 --ref 01-cover-gym-tips.png
done
