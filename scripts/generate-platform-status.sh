#!/bin/bash
# =============================================================================
# Script: generate-platform-status.sh
# Purpose: Aggregate the JSON reports written by scripts/validate-golden-path-*.sh
#          into docs/PLATFORM_STATUS.md - a machine-generated status page,
#          not a hand-typed one. Part of the "make done mean verified"
#          initiative (docs/elite-engineering-bridge-plan.md, Phase 1).
#
# Reads: reports/golden-path-<plane>-validation-*.json (most recent per plane) and
#        reports/suite-<suite>-<environment>-*.json (most recent per suite and environment, #3417)
# Writes: docs/PLATFORM_STATUS.md
#
# Each report is expected to have: .plane, .timestamp, .summary.total,
# .summary.passed, .summary.failed. Missing/malformed reports are rendered
# as "no data" rather than crashing the whole generation - one broken plane
# script should not hide the other 7 planes' real status.
# =============================================================================
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPORTS_DIR="${ROOT_DIR}/reports"
OUTPUT_FILE="${ROOT_DIR}/docs/PLATFORM_STATUS.md"
RUN_URL="${GITHUB_SERVER_URL:-}/${GITHUB_REPOSITORY:-}/actions/runs/${GITHUB_RUN_ID:-}"
GENERATED_AT="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

PLANES=(devex dora gitops observability pipeline progressive-delivery resources security)
# The nightly suites the page always lists (#3417); a suite that reports nothing shows "no data".
SUITES=(golden-path-verification aks-smoke release-gate-lan lan-smoke-report golden-path-acceptance member-journeys)

{
  echo "# Platform Status"
  echo
  echo "> **Machine-generated. Do not hand-edit.** Produced by \`scripts/generate-platform-status.sh\`"
  echo "> from the latest \`scripts/validate-golden-path-*.sh\` reports. Regenerated nightly and"
  echo "> on-demand by \`.github/workflows/golden-path-verification.yml\`."
  echo ">"
  if [ -n "${GITHUB_RUN_ID:-}" ]; then
    echo "> Last run: $GENERATED_AT — [workflow run]($RUN_URL)"
  else
    echo "> Last run: $GENERATED_AT (local/manual run, no workflow link)"
  fi
  echo
  echo "| Plane | Status | Passed / Total | Last Checked |"
  echo "|---|---|---|---|"

  # A plane's reports are golden-path-<plane>-validation-<ts>.json (platform planes) or
  # golden-path-<plane>-<service>-validation-<ts>.json (one per golden-path service); each
  # service gets its own row, from its newest report.
  for plane in "${PLANES[@]}"; do
    reports=()
    while IFS= read -r f; do [ -n "$f" ] && reports+=("$f"); done < <(find "$REPORTS_DIR" -maxdepth 1 -name "golden-path-${plane}-*validation-*.json" 2> /dev/null | sort)
    services=()
    for f in ${reports[@]+"${reports[@]}"}; do
      base="$(basename "$f")"
      svc="${base#golden-path-"${plane}"-}"
      svc="${svc%%validation-*}"
      svc="${svc%-}"
      services+=("$svc")
    done
    if [ "${#services[@]}" -eq 0 ]; then
      echo "| $plane | ⚪ no data | — | never |"
      continue
    fi

    while IFS= read -r svc; do
      latest=""
      for f in "${reports[@]}"; do
        base="$(basename "$f")"
        s2="${base#golden-path-"${plane}"-}"
        s2="${s2%%validation-*}"
        s2="${s2%-}"
        [ "$s2" = "$svc" ] && latest="$f"
      done
      label="$plane"
      [ -n "$svc" ] && label="$plane ($svc)"

      total="$(python3 -c "import json; d=json.load(open('$latest')); print(d.get('summary', {}).get('total', 0))" 2> /dev/null || echo 0)"
      passed="$(python3 -c "import json; d=json.load(open('$latest')); print(d.get('summary', {}).get('passed', 0))" 2> /dev/null || echo 0)"
      timestamp="$(python3 -c "import json; d=json.load(open('$latest')); print(d.get('timestamp', 'unknown'))" 2> /dev/null || echo unknown)"

      if [ "$total" = "0" ]; then
        status="⚪ no checks defined"
      elif [ "$passed" = "$total" ]; then
        status="🟢 all passed"
      elif [ "$passed" = "0" ]; then
        status="🔴 all failed"
      else
        status="🟡 partial"
      fi

      echo "| $label | $status | ${passed}/${total} | $timestamp |"
    done < <(printf '%s\n' ${services[@]+"${services[@]}"} | sort -u)
  done

  echo
  echo "## Nightly suites"
  echo
  echo "One row per suite and environment, from each suite's newest \`reports/suite-<suite>-<environment>-*.json\`"
  echo "(#3417). A suite with no report shows no data, never green. The last column marks the last 7 nights,"
  echo "oldest first (🟢 passed, 🔴 failed or tested nothing, ⚪ no run); the weekly acceptance suite gets one mark."
  echo
  echo "| Suite | Environment | Result | Passed | Failed | Skipped | Run | Finished | Last 7 nights |"
  echo "|---|---|---|---|---|---|---|---|---|"
  STATUS_TODAY="${STATUS_TODAY:-$(date -u +%Y-%m-%d)}" python3 - "$REPORTS_DIR" "${SUITES[@]}" << 'PY'
import datetime as dt, json, os, sys
from pathlib import Path

WEEKLY = {"golden-path-acceptance"}
reports_dir, suites = Path(sys.argv[1]), sys.argv[2:]
today = dt.date.fromisoformat(os.environ["STATUS_TODAY"])
nights = [(today - dt.timedelta(days=d)).isoformat() for d in range(6, -1, -1)]
runs = {}
for f in sorted(reports_dir.glob("suite-*.json")):
    try:
        r = json.loads(f.read_text())
        key = (r["suite"], r["environment"])
    except (ValueError, KeyError, TypeError):
        continue
    runs.setdefault(key, []).append(r)
for rs in runs.values():
    rs.sort(key=lambda r: str(r.get("finished_at", "")))


def result(r):
    s = r.get("summary", {})
    passed, failed = (int(s.get(k, 0) or 0) for k in ("passed", "failed"))
    if r.get("conclusion", "") == "error" or passed + failed == 0:
        return "🔴 tested nothing"
    if failed or r.get("conclusion", "") != "success":
        return "🔴 failed"
    return "🟢 passed"


def marks(suite, rs):
    newest = {}
    for r in rs:
        newest[str(r.get("finished_at", ""))[:10]] = r
    if suite in WEEKLY:
        recent = [n for n in nights if n in newest]
        if not recent:
            return "⚪ none this week"
        return f"{result(newest[recent[-1]])[0]} week of {recent[-1]}"
    return "".join(result(newest[n])[0] if n in newest else "⚪" for n in nights)


for suite in suites + sorted({s for s, _ in runs if s not in suites}):
    envs = sorted(e for s, e in runs if s == suite)
    if not envs:
        print(f"| {suite} | — | ⚪ no data | | | | | never | |")
        continue
    for env in envs:
        rs = runs[(suite, env)]
        r = rs[-1]
        s = r.get("summary", {})
        passed, failed, skipped = (int(s.get(k, 0) or 0) for k in ("passed", "failed", "skipped"))
        run = f"[run]({r['run_url']})" if r.get("run_url") else ""
        finished = r.get("finished_at", "unknown")
        print(f"| {suite} | {env} | {result(r)} | {passed} | {failed} | {skipped} | {run} | {finished} | {marks(suite, rs)} |")
PY

  echo
  echo "## What this replaces"
  echo
  echo "Prior to this, \`docs/BACKLOG.md\`'s per-phase status tables were hand-typed and"
  echo "drifted from reality in both directions (see the Phase 2 audit this file's"
  echo "generation was born from). This page is the single source of truth for"
  echo "\"is it actually working right now\" - \`BACKLOG.md\` should link here, not"
  echo "duplicate a status claim."
} > "$OUTPUT_FILE"

echo "Wrote $OUTPUT_FILE"
