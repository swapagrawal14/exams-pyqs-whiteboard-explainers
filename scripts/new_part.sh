#!/usr/bin/env bash
# Scaffold a new part folder from template/: bash scripts/new_part.sh parts/<book>-<subject>-<paper>
# Creates pyq.json, scenes.json, scenes.py, script.md and empty raw/ book/ img/ folders. Never overwrites.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; D="${1:?usage: new_part.sh <project-dir>}"
mkdir -p "$D"/{raw,book,img,vo,sfx}
for f in pyq.json scenes.json scenes.py script.md; do
  [ -e "$D/$f" ] && echo "keep $D/$f" || { cp "$HERE/../template/$f" "$D/$f"; echo "new  $D/$f"; }
done
echo "Next: fill script.md (docs/SCRIPT_FORMAT.md), then pyq.json + scenes.json, then SKILL.md step 3."
