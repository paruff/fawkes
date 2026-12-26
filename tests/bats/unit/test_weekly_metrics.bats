#!/usr/bin/env bats
# scripts/weekly-metrics.sh: rework per skill from the Skills-Used trailer, over 28 days (#3061,
# AC-SKILL-01, 02, 04 in docs/ai-sdlc/skills-suite/spec.md), without changing the 7-day rate.
# gh is stubbed from tests/fixtures/weekly-metrics/prs.json; the real one is never called.

bats_require_minimum_version 1.5.0

setup() {
  REPO="${BATS_TEST_TMPDIR}/repo"
  SCRIPT="${REPO}/scripts/weekly-metrics.sh"
  METRICS="${REPO}/docs/METRICS.md"
  mkdir -p "${REPO}/scripts" "${REPO}/docs" "${BATS_TEST_TMPDIR}/bin"
  cp "${BATS_TEST_DIRNAME}/../../../scripts/weekly-metrics.sh" "$SCRIPT"
  cp "${BATS_TEST_DIRNAME}/../../../docs/METRICS.md" "$METRICS"
  export FIXTURE="${BATS_TEST_DIRNAME}/../../fixtures/weekly-metrics/prs.json"
  export LOG="${BATS_TEST_TMPDIR}/gh.log"
  cat > "${BATS_TEST_TMPDIR}/bin/gh" << 'STUB'
#!/usr/bin/env bash
echo "$*" >> "$LOG"
if [[ "$1 $2" == "pr list" ]]; then
  since=""
  while [[ $# -gt 0 ]]; do
    [[ "$1" == "--search" ]] && since="${2#merged:>=}"
    shift
  done
  jq --arg since "$since" '[.prs[]
    | {number, title, mergedAt: (now - .merged_days_ago * 86400 | floor | todate)}
    | select(.mergedAt >= $since)]' "$FIXTURE"
elif [[ "$1 $2" == "pr view" ]]; then
  jq --argjson n "$3" '.prs[] | select(.number == $n) | {number, commits}' "$FIXTURE"
else
  exit 1
fi
STUB
  chmod +x "${BATS_TEST_TMPDIR}/bin/gh"
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
}

@test "the overall 7-day rate is unchanged: 3 of the 4 AI PRs merged in the last 7 days" {
  run "$SCRIPT" --dry-run
  [ "$status" -eq 2 ]
  [[ "$output" == *"STATUS: RED — Rework rate 75.0% (3/4 AI-assisted PRs"* ]]
}

@test "AC-SKILL-02: --dry-run prints the per-skill table and coverage over 28 days" {
  run "$SCRIPT" --dry-run
  [[ "$output" == *"AI-assisted PRs in 28 days: 10, with a Skills-Used trailer: 9 (coverage 90.0 %)"* ]]
  [[ "$output" == *"Baseline (all AI-assisted PRs): 50.0 % (5/10)"* ]]
  [[ "$output" == *"| Skill | PRs | Reworked | Rework rate | vs baseline |"* ]]
  [[ "$output" == *"| alpha | 5 | 3 | 60.0 % | +10.0 |"* ]]
}

@test "AC-SKILL-01: trailers are unioned per PR, lower-cased, and a PR without one is unknown" {
  run "$SCRIPT" --dry-run
  # #104 lists alpha twice and Beta once over three commits; #105 says none, then alpha.
  [[ "$output" == *"| beta | 2 | 1 | n<5 | n<5 |"* ]]
  [[ "$output" == *"| none | 3 | 2 | n<5 | n<5 |"* ]]
  [[ "$output" == *"| unknown | 1 | 0 | n<5 | n<5 |"* ]]
  # Rows are skills by PR count, then none and unknown.
  table=$(grep -E '^\| (alpha|beta|none|unknown) ' <<< "$output" | cut -d' ' -f2 | paste -sd' ')
  [ "$table" = "alpha beta none unknown" ]
}

@test "AC-SKILL-04: a skill with fewer than 5 PRs shows no verdict" {
  run "$SCRIPT" --dry-run
  [[ "$output" == *"| beta | 2 | 1 | n<5 | n<5 |"* ]]
  run ! grep -E '^\| beta \|.*%' <<< "$output"
}

@test "only AI-assisted PRs in the 28-day window are counted" {
  run "$SCRIPT" --dry-run
  # #111 (31 days) and #120 (no Co-Authored-By) both list alpha; alpha stays at 5.
  [[ "$output" == *"| alpha | 5 |"* ]]
  run ! grep -qx "pr view 111 .*" "$LOG"
}

@test "--dry-run changes no file" {
  before=$(sha256sum "$METRICS")
  run "$SCRIPT" --dry-run
  [ "$(sha256sum "$METRICS")" = "$before" ]
}

@test "a real run writes the per-skill table to docs/METRICS.md, replacing the last one" {
  run "$SCRIPT"
  [ "$status" -eq 2 ]
  grep -qx "| alpha | 5 | 3 | 60.0 % | +10.0 |" "$METRICS"
  run "$SCRIPT"
  [ "$(grep -cx '| alpha | 5 | 3 | 60.0 % | +10.0 |' "$METRICS")" -eq 1 ]
}
