#!/usr/bin/env bash
# scripts/run-unit-tests.sh — run every offline test suite in this repo.
#
# One entry point so pre-commit, preflight, and CI run exactly the same set.
# Previously each suite was invoked ad hoc, and most were wired
# to nothing at all.
#
# All suites are offline and dependency-free: they use vendored fixtures. That is what makes them
# safe to run on every commit — a test that needs the network or a pip install
# is a test whose result depends on the machine, not the code.
#
# Exit 0 = every suite passed. Exit 1 = at least one failed.
set -euo pipefail

cd "$(dirname "$0")/.." || exit 1

SUITES=(
  scripts/test-check-secret-detection.sh
  scripts/test-artifact-chain.sh
  scripts/test-check-pr-size.sh
  scripts/test-hooks-doctor.sh
  scripts/test-dojo-feedback-intent.sh
  scripts/test-coverage-services.sh
  scripts/test-hook-venv.sh
  scripts/test-detect-drift.sh
)

failed=0
results=()

for suite in "${SUITES[@]}"; do
  name="$(basename "$suite" .sh)"
  if [[ ! -f "$suite" ]]; then
    results+=("MISSING  $name")
    failed=1
    continue
  fi
  if out="$(bash "$suite" 2>&1)"; then
    # A passing suite need not print a marker line; a miss must not kill the runner (set -e + pipefail).
    last="$(printf '%s\n' "$out" | { grep -E '✅|passed|PASSED|BEHAVED' || true; } | tail -1 | sed 's/^[[:space:]]*//')"
    results+=("PASS     $name — ${last:-ok}")
  else
    results+=("FAIL     $name")
    failed=1
    printf '\n─── %s failed ───\n%s\n\n' "$name" "$out" >&2
  fi
done

echo "Unit test suites (${#SUITES[@]}):"
for line in "${results[@]}"; do
  echo "  $line"
done

if [[ "$failed" -ne 0 ]]; then
  echo
  echo "run-unit-tests: FAILED" >&2
  exit 1
fi

echo "run-unit-tests: all ${#SUITES[@]} suites passed."
