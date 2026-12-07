#!/usr/bin/env bash
# Pre-commit: same checks as .github/workflows/skill-lint.yml. Args: changed SKILL.md files.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
for f in "$@"; do
  name=$(basename "$(dirname "$f")")
  if grep -qxF "$name" .agents/skills/_lint/allowlist.txt; then
    echo "$name is on the skill-lint allowlist: fix it to pass the schema and remove it from allowlist.txt" >&2
    exit 1
  fi
done
python3 .agents/skills/_lint/check_router.py
python3 .agents/skills/_lint/check.py
