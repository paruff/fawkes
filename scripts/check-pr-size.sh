#!/usr/bin/env bash
# scripts/check-pr-size.sh — local pre-push twin of the 400-line PR size gate
# (.github/workflows/ci-pr-size.yml). Counts added+deleted lines between the
# merge-base of <base-ref> and <head-ref>; lockfiles are excluded, renames
# followed. Offline, report-only.
#
# There is no override flag: the CI override is the `large-pr-approved` label,
# which only a human applies. A human who has it pushes with SKIP=pr-size.
#
# Usage: scripts/check-pr-size.sh [base-ref=origin/main] [head-ref=HEAD]
set -euo pipefail

BASE="${1:-origin/main}"
HEAD_REF="${2:-HEAD}"
LIMIT=400

base="$(git merge-base "$BASE" "$HEAD_REF")" || {
  echo "cannot find merge-base with $BASE (run: git fetch origin main)" >&2
  exit 2
}

# Binary files show "-" for both counts; treat as 0.
total="$(git diff --numstat -M "$base" "$HEAD_REF" -- . \
  ':(exclude,glob)**/package-lock.json' ':(exclude,glob)**/yarn.lock' ':(exclude,glob)**/pnpm-lock.yaml' \
  ':(exclude,glob)**/poetry.lock' ':(exclude,glob)**/uv.lock' ':(exclude,glob)**/Cargo.lock' \
  ':(exclude,glob)**/go.sum' ':(exclude,glob)**/Chart.lock' ':(exclude,glob)**/.terraform.lock.hcl' \
  | awk '{ if ($1 != "-") s += $1 + $2 } END { print s + 0 }')"

echo "PR size: ${total} lines changed vs ${BASE} (limit: ${LIMIT}, lockfiles excluded)"
if [ "$total" -gt "$LIMIT" ]; then
  cat >&2 << MSG
❌ PR size: ${total} lines changed (limit: ${LIMIT})

Large PRs are harder to review and more likely to introduce defects.
Split this into smaller, focused PRs. Only a human may override, by applying
the \`large-pr-approved\` label to the PR (then push with SKIP=pr-size).
MSG
  exit 1
fi
