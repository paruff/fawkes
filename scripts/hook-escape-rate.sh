#!/usr/bin/env bash
# scripts/hook-escape-rate.sh [N] — of the last N merged PRs (default 30), how many
# had a FIRST CI run that failed on a check a local hook also covers (#2730)?
# Rework signal for docs/METRICS.md; target < 10%. Needs `gh auth login`.
# shortcut: only the Pre-commit and Commit Lint workflows, the first run per branch;
# add a workflow to COVERED when another hook gets a CI twin.
set -euo pipefail
n="${1:-30}"
COVERED=("pre-commit.yml" "ci-commit-lint.yml")
total=0 escaped=0
while read -r branch; do
  total=$((total + 1))
  for wf in "${COVERED[@]}"; do
    first="$(gh run list --workflow "$wf" --branch "$branch" --event pull_request --limit 50 \
      --json conclusion,createdAt --jq 'sort_by(.createdAt) | .[0].conclusion // ""')"
    if [[ "$first" == "failure" ]]; then
      escaped=$((escaped + 1))
      break
    fi
  done
done < <(gh pr list --state merged --limit "$n" --json headRefName --jq '.[].headRefName')
[[ $total -gt 0 ]] || {
  echo "hook-escape-rate: no merged PRs found" >&2
  exit 1
}
echo "escaped=$escaped total=$total rate=$(python3 -c "print(round(100*$escaped/$total,1))")%"
