#!/usr/bin/env bash
# Pre-commit: same checks as .github/workflows/skill-lint.yml. Args: changed SKILL.md files.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
# The ratchet applies to the files a commit touches: `--all-files` passes every
# SKILL.md, and CI compares with the base commit, so only the staged set counts.
staged="$(git diff --cached --name-only)"
for f in "$@"; do
  grep -qxF -- "$f" <<< "$staged" || continue
  name=$(basename "$(dirname "$f")")
  if grep -qxF "$name" .agents/skills/_lint/allowlist.txt; then
    echo "$name is on the skill-lint allowlist: fix it to pass the schema and remove it from allowlist.txt" >&2
    exit 1
  fi
done
python3 .agents/skills/_lint/check_router.py
python3 .agents/skills/_lint/check.py
