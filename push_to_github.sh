#!/usr/bin/env bash
set -euo pipefail
REMOTE="https://github.com/3more102/vegacore.git"
if ! command -v git >/dev/null 2>&1; then
  echo "ERROR: git is not installed." >&2
  exit 1
fi
if [ ! -d .git ]; then git init; fi
git branch -M main
git add .
if ! git diff --cached --quiet; then
  git commit -m "Initial VegaCore V2 release"
fi
if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REMOTE"
else
  git remote add origin "$REMOTE"
fi
git push -u origin main
