#!/usr/bin/env bash
# Apply the fixers the commit-stage hooks only check: ruff (lint + format) and shfmt, on the files
# changed against origin/main (committed, staged or not). Re-stage what it changes, then commit.
# The flags match .pre-commit-config.yaml.
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
changed() { git diff --name-only --diff-filter=ACMR origin/main -- "$@"; }

# the skeleton holds ${{ }} placeholders, so ruff cannot parse it (see tests/unit/test_python_skeleton_lint.py)
py=()
while IFS= read -r f; do [[ -n "$f" ]] && py+=("$f"); done < <(changed '*.py' | grep -vE '^(templates/.*/skeleton|tests/fixtures/python-fawkes-path)/' || true)
sh=()
while IFS= read -r f; do [[ -n "$f" ]] && sh+=("$f"); done < <(changed '*.sh' | grep -v '^scripts/buildplatform\.sh$' || true)

if ((${#py[@]})); then
  ruff check --fix "${py[@]}" || true
  ruff format "${py[@]}"
fi
if ((${#sh[@]})); then
  command -v shfmt > /dev/null || {
    echo "fix.sh: shfmt not installed, skipping shell files" >&2
    exit 0
  }
  shfmt -i 2 -ci -bn -sr -w "${sh[@]}"
fi
echo "fix.sh: done (${#py[@]} python, ${#sh[@]} shell files); review with git diff, then re-stage"
