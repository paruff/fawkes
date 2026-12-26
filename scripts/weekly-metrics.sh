#!/usr/bin/env bash
# =============================================================================
# FILE:    scripts/weekly-metrics.sh
# PURPOSE: Compute Rework Rate from real GitHub PR history, print a
#          traffic-light status (GREEN / YELLOW / RED), and update the
#          baseline table in docs/METRICS.md. Also reports rework per skill
#          (see PER SKILL below).
# USAGE:   ./scripts/weekly-metrics.sh [OPTIONS]
#
# OPTIONS:
#   -r, --repo OWNER/REPO  GitHub repo to query (default: paruff/fawkes)
#   -d, --dry-run          Print status but do not modify docs/METRICS.md
#   -h, --help             Show this help message
#
# DEFINITION (resolved 2026-09-16 from Google DORA's AI-era research —
# services.google.com/fh/files/misc/2025_dora_ai_capabilities_model.pdf,
# .../2025_state_of_ai_assisted_software_development.pdf,
# .../dora-roi-of-ai-assisted-software-development-2026.pdf — see
# docs/research/dora/README.md for the reference table; those PDFs are
# image/CID-font marketing documents with no extractable text layer via
# this repo's tooling, so the resolved definition below is grounded in
# the DORA 2026 framing already embedded in this repo's own Grafana panel
# (platform/apps/grafana-dashboards/dora-metrics-dashboard-configmap.yaml:
# "Fraction of AI output requiring rework ... rework = 1 - acceptance rate"),
# which is the most specific in-repo source and is dated DORA 2026 — the
# same vintage as the ROI report):
#
#   Rework Rate = AI-assisted merged PRs that needed a fix/revert follow-up
#                 within 7 days, ÷ total AI-assisted merged PRs in the window.
#
#   "AI-assisted" = the PR's commits carry a `Co-Authored-By: Claude` trailer
#   (this repo's own attribution convention — 322 real commits already carry
#   it, so this is a signal that already exists, not a new label convention
#   to adopt). "Fix/revert follow-up" = another PR merged within 7 days whose
#   Conventional Commit type (already CI-enforced, AGENTS.md SS7) is fix or
#   revert. This approximates "AI output requiring rework" without needing
#   IDE-level suggestion accept/reject telemetry Fawkes doesn't collect.
#
#   Previously (before 2026-09-16) this script queried Apache DevLake's
#   rework-rate API. DevLake was decommissioned this session in favor of
#   native PromQL DORA metrics (platform/apps/prometheus/rules/dora.yml);
#   this rewrite replaces the dead DevLake dependency with the definition
#   above, computed directly from GitHub via `gh`.
#
#   KNOWN LIMITATION, honestly labeled rather than hidden: "follow-up" is
#   time-proximity only (any fix/revert PR merged in the next 7 days), not
#   file-overlap with the AI PR's actual changed files — checking overlap
#   needs a `gh pr view --json files` call per candidate PR, and on a repo
#   merging 200+ PRs per 14 days (confirmed live 2026-09-16) that's real
#   added API/session cost for a weekly script. On a fast-moving week this
#   over-counts (an unrelated fix PR within 7 days still counts as
#   "rework"), so the number should be read as an upper bound, not a
#   precise rate, until file-overlap is added as a follow-up refinement.
#
# PER SKILL (#3061, docs/ai-sdlc/skills-suite/spec.md): over the last 28 days,
#   each AI-assisted PR's skills are the union of the `Skills-Used:` trailers
#   on its commits; a PR with none is `unknown`, one that says only `none` is
#   `none`. Per skill: PRs, reworked (same 7-day follow-up test as above),
#   rate, and points above or below the rate of all AI-assisted PRs in those
#   28 days. Fewer than 5 PRs shows `n<5`, no rate. Coverage = PRs with a
#   trailer / AI-assisted PRs. The overall rate above stays 7 days. Printed,
#   and written between the skills-rework markers in docs/METRICS.md.
#
# EXIT CODES:
#   0  GREEN  — rework rate < 10 %
#   1  YELLOW — rework rate 10-20 %
#   2  RED    — rework rate > 20 %
#   3  ERROR  — could not reach GitHub, parse response, or no AI-assisted
#               PRs in window (N/A, not a failure — printed and exits 0)
# =============================================================================

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
NC='\033[0m'

REPO="${REPO:-paruff/fawkes}"
DRY_RUN=false
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
METRICS_FILE="${REPO_ROOT}/docs/METRICS.md"
TODAY="$(date -u +%Y-%m-%d)"
# Reporting window: AI-assisted PRs must have merged in the last 7 days.
WEEK_AGO="$(date -u -d '7 days ago' +%Y-%m-%d 2> /dev/null \
  || date -u -v-7d +%Y-%m-%d 2> /dev/null \
  || true)"
# Per-skill window: 28 days (spec D5). PRs are fetched from here, which also
# covers every follow-up to a PR in the 7-day window.
SKILL_START="$(date -u -d '28 days ago' +%Y-%m-%d 2> /dev/null \
  || date -u -v-28d +%Y-%m-%d 2> /dev/null \
  || true)"
if [[ -z "${SKILL_START}" || -z "${WEEK_AGO}" ]]; then
  echo "ERROR: Could not compute relative dates. Install GNU coreutils or ensure BSD date is available." >&2
  exit 3
fi

usage() {
  grep '^# ' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
  exit 0
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -r | --repo)
      REPO="$2"
      shift 2
      ;;
    -d | --dry-run)
      DRY_RUN=true
      shift
      ;;
    -h | --help)
      usage
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      ;;
  esac
done

log() { echo -e "${BOLD}[weekly-metrics]${NC} $*"; }
err() { echo -e "${RED}[weekly-metrics] ERROR:${NC} $*" >&2; }

require_cmd() {
  if ! command -v "$1" &> /dev/null; then
    err "Required command not found: $1"
    exit 3
  fi
}

require_cmd gh
require_cmd jq
require_cmd python3

# ---------------------------------------------------------------------------
# Fetch merged PRs (title + mergedAt only — cheap) for the 28-day window.
# Deliberately NOT requesting --json commits here: on a repo with heavy PR
# volume (this one merges 200+ PRs per 14 days some weeks) the commits
# field's nested authors/messages connections blow GitHub's GraphQL
# 500,000-node query budget even at --limit 50. Confirmed live 2026-09-16.
# Commit bodies are fetched per-PR below, only for the much smaller subset
# that actually needs them (AI-assisted candidates in the 28-day window).
# ---------------------------------------------------------------------------
log "Querying ${REPO} for merged PRs since ${SKILL_START} …"

PR_LIMIT=1000
PRS_JSON=$(gh pr list \
  --repo "${REPO}" \
  --state merged \
  --search "merged:>=${SKILL_START}" \
  --json number,title,mergedAt \
  --limit "${PR_LIMIT}") || {
    err "Failed to query GitHub PRs via gh CLI. Is 'gh auth status' logged in?"
    exit 3
  }

if [[ "$(echo "${PRS_JSON}" | jq length)" -ge "${PR_LIMIT}" ]]; then
  err "gh returned ${PR_LIMIT} PRs, the limit; the oldest may be missing from the per-skill table"
fi

# Candidates for "AI-assisted" (needs a commits lookup): PRs merged inside
# the 28-day per-skill window, which contains the 7-day reporting window.
AI_CANDIDATE_NUMBERS=$(echo "${PRS_JSON}" \
  | jq -r --arg start "${SKILL_START}" '.[] | select(.mergedAt >= $start) | .number')

AI_COMMITS_JSON="[]"
if [[ -n "${AI_CANDIDATE_NUMBERS}" ]]; then
  AI_COMMITS_JSON="["
  first=true
  while read -r num; do
    [[ -z "${num}" ]] && continue
    c=$(gh pr view "${num}" --repo "${REPO}" --json number,commits 2> /dev/null) || continue
    if [[ "${first}" == "true" ]]; then first=false; else AI_COMMITS_JSON+=","; fi
    AI_COMMITS_JSON+="${c}"
  done <<< "${AI_CANDIDATE_NUMBERS}"
  AI_COMMITS_JSON+="]"
fi

# ---------------------------------------------------------------------------
# Classify and compute the ratio in Python (reliable ISO-8601 date math,
# avoids bash/date GNU-vs-BSD divergence that plagued the DevLake version).
# JSON goes to temp files, not stdin — a heredoc's `<<` already claims the
# Python process's stdin, so piping JSON in too would silently drop it.
# ---------------------------------------------------------------------------
PRS_JSON_FILE="$(mktemp)"
COMMITS_JSON_FILE="$(mktemp)"
SKILL_TABLE_FILE="$(mktemp)"
trap 'rm -f "${PRS_JSON_FILE}" "${COMMITS_JSON_FILE}" "${SKILL_TABLE_FILE}"' EXIT
echo "${PRS_JSON}" > "${PRS_JSON_FILE}"
echo "${AI_COMMITS_JSON}" > "${COMMITS_JSON_FILE}"

RESULT=$(
  python3 - "${WEEK_AGO}" "${TODAY}" "${PRS_JSON_FILE}" "${COMMITS_JSON_FILE}" \
    "${SKILL_START}" "${SKILL_TABLE_FILE}" << 'PYEOF'
import json, re, sys
from datetime import datetime, timedelta, timezone

with open(sys.argv[3]) as f:
    prs = json.load(f)
with open(sys.argv[4]) as f:
    commits_by_pr = {c["number"]: c.get("commits", []) for c in json.load(f)}

# The 7-day window starts at sys.argv[1]. Before #3061 this was the 14-day
# lookback, and only PRs from the last 7 days had commits fetched, so only
# they could be AI-assisted; commits now cover 28 days, so the start is
# passed explicitly to keep the same PRs in the overall rate.
window_start = datetime.fromisoformat(sys.argv[1]).replace(tzinfo=timezone.utc)
window_end = datetime.fromisoformat(sys.argv[2]).replace(tzinfo=timezone.utc) + timedelta(days=1)
skill_start = datetime.fromisoformat(sys.argv[5]).replace(tzinfo=timezone.utc)

def is_ai_assisted(pr):
    for c in commits_by_pr.get(pr["number"], []):
        body = (c.get("messageBody", "") or "") + (c.get("messageHeadline", "") or "")
        if "Co-Authored-By: Claude" in body:
            return True
    return False

CONVENTIONAL_FIX_RE = re.compile(r'^(fix|revert)(\(.+\))?!?:', re.IGNORECASE)

def is_fix_or_revert(pr):
    return bool(CONVENTIONAL_FIX_RE.match(pr["title"].strip()))

for pr in prs:
    pr["_merged_at"] = datetime.fromisoformat(pr["mergedAt"].replace("Z", "+00:00"))

# Only count AI-assisted PRs actually merged inside the 7-day reporting window
ai_prs_in_window = [
    pr for pr in prs
    if window_start <= pr["_merged_at"] < window_end and is_ai_assisted(pr)
]

fix_revert_prs = [pr for pr in prs if is_fix_or_revert(pr)]

def is_reworked(ai_pr):
    deadline = ai_pr["_merged_at"] + timedelta(days=7)
    followups = [
        fr for fr in fix_revert_prs
        if ai_pr["_merged_at"] < fr["_merged_at"] <= deadline and fr["number"] != ai_pr["number"]
    ]
    return bool(followups)

reworked = 0
for ai_pr in ai_prs_in_window:
    if is_reworked(ai_pr):
        reworked += 1

# --- Per skill, 28 days (AC-SKILL-01, 02, 04) ---
SKILLS_USED_RE = re.compile(r'^\s*Skills-Used:(.*)$', re.IGNORECASE | re.MULTILINE)
MIN_N = 5

def skills_used(pr):
    """Union of Skills-Used names over the PR's commits; unknown when none names a skill or none."""
    names = set()
    for c in commits_by_pr.get(pr["number"], []):
        for m in SKILLS_USED_RE.finditer(c.get("messageBody", "") or ""):
            names.update(n.strip().lower() for n in m.group(1).split(",") if n.strip())
    names.discard("unknown")
    if not names:
        return {"unknown"}
    real = names - {"none"}
    return real or {"none"}

def pct(n, d):
    return round(100.0 * n / d, 1)

skill_prs = [
    pr for pr in prs
    if skill_start <= pr["_merged_at"] < window_end and is_ai_assisted(pr)
]
rows = {}
for pr in skill_prs:
    hit = is_reworked(pr)
    for name in skills_used(pr):
        n, r = rows.get(name, (0, 0))
        rows[name] = (n + 1, r + hit)

total28 = len(skill_prs)
lines = [f"- Merged {sys.argv[5]} to {sys.argv[2]}, by the `Skills-Used` trailer; n<5 shows no verdict"]
if total28 == 0:
    lines.append("- AI-assisted PRs in 28 days: 0")
else:
    covered = total28 - rows.get("unknown", (0, 0))[0]
    reworked28 = sum(is_reworked(pr) for pr in skill_prs)
    base = pct(reworked28, total28)
    lines.append(f"- AI-assisted PRs in 28 days: {total28}, with a Skills-Used trailer: {covered} "
                 f"(coverage {pct(covered, total28)} %)")
    lines.append(f"- Baseline (all AI-assisted PRs): {base} % ({reworked28}/{total28})")
    lines += ["", "| Skill | PRs | Reworked | Rework rate | vs baseline |", "|---|---|---|---|---|"]
    order = sorted((k for k in rows if k not in ("none", "unknown")), key=lambda k: (-rows[k][0], k))
    for name in order + [k for k in ("none", "unknown") if k in rows]:
        n, r = rows[name]
        if n < MIN_N:
            rate_s = diff_s = "n<5"
        else:
            rate = pct(r, n)
            diff = round(rate - base, 1)
            rate_s, diff_s = f"{rate} %", ("0.0" if diff == 0 else f"{diff:+.1f}")
        lines.append(f"| {name} | {n} | {r} | {rate_s} | {diff_s} |")
with open(sys.argv[6], "w") as f:
    f.write("\n".join(lines) + "\n")

total = len(ai_prs_in_window)
if total == 0:
    print("NA")
else:
    rate = round(100.0 * reworked / total, 1)
    print(f"{rate} {reworked} {total}")
PYEOF
) || {
  err "Failed to classify PRs (see traceback above)"
  exit 3
}

# Print the per-skill table, and outside --dry-run write it between the
# markers in docs/METRICS.md (python3 for the same reasons as the baseline
# row below).
report_skills() {
  log "Rework per skill (28 days):"
  cat "${SKILL_TABLE_FILE}"
  echo ""
  [[ "${DRY_RUN}" == "true" ]] && return 0
  if [[ ! -f "${METRICS_FILE}" ]]; then
    err "docs/METRICS.md not found at ${METRICS_FILE}"
    exit 3
  fi
  python3 - "${METRICS_FILE}" "${SKILL_TABLE_FILE}" << 'PYEOF'
import sys

path, table_path = sys.argv[1], sys.argv[2]
start, end = "<!-- skills-rework:start -->", "<!-- skills-rework:end -->"
with open(path) as f:
    text = f.read()
with open(table_path) as f:
    table = f.read()
if start not in text or end not in text:
    sys.exit(f"Could not find the {start} / {end} markers in {path}")
head, rest = text.split(start, 1)
_, tail = rest.split(end, 1)
with open(path, "w") as f:
    f.write(head + start + "\n\n" + table + "\n" + end + tail)
PYEOF
  log "Per-skill table written to ${METRICS_FILE}."
}

if [[ "${RESULT}" == "NA" ]]; then
  echo ""
  log "No AI-assisted (Co-Authored-By: Claude) PRs merged in the last 7 days — nothing to report."
  echo ""
  report_skills
  exit 0
fi

read -r REWORK_RATE REWORKED_COUNT TOTAL_COUNT <<< "${RESULT}"

STATUS=$(awk -v rate="${REWORK_RATE}" 'BEGIN {
  if (rate + 0 < 10)       { print "GREEN" }
  else if (rate + 0 <= 20) { print "YELLOW" }
  else                     { print "RED" }
}')

echo ""
case "${STATUS}" in
  GREEN)
    echo -e "${GREEN}${BOLD}●  STATUS: GREEN — Rework rate ${REWORK_RATE}% (${REWORKED_COUNT}/${TOTAL_COUNT} AI-assisted PRs, healthy, < 10%)${NC}"
    echo -e "${GREEN}   No action required.${NC}"
    EXIT_CODE=0
    ;;
  YELLOW)
    echo -e "${YELLOW}${BOLD}●  STATUS: YELLOW — Rework rate ${REWORK_RATE}% (${REWORKED_COUNT}/${TOTAL_COUNT} AI-assisted PRs, watch, 10-20%)${NC}"
    echo -e "${YELLOW}   Add a retro item and review recent AI-assisted PRs for patterns.${NC}"
    EXIT_CODE=1
    ;;
  RED)
    echo -e "${RED}${BOLD}●  STATUS: RED — Rework rate ${REWORK_RATE}% (${REWORKED_COUNT}/${TOTAL_COUNT} AI-assisted PRs, critical, > 20%)${NC}"
    echo -e "${RED}   Stop new feature work. Open a P1 issue and run a root-cause analysis.${NC}"
    EXIT_CODE=2
    ;;
esac
echo ""

report_skills

# ---------------------------------------------------------------------------
# Update docs/METRICS.md baseline table
# ---------------------------------------------------------------------------
if [[ "${DRY_RUN}" == "true" ]]; then
  log "Dry-run mode — skipping update of ${METRICS_FILE}"
else
  if [[ ! -f "${METRICS_FILE}" ]]; then
    err "docs/METRICS.md not found at ${METRICS_FILE}"
    exit 3
  fi

  log "Updating baseline table in ${METRICS_FILE} …"

  NEW_ROW="| ${TODAY} | ${REWORK_RATE} % | ${STATUS} | Auto-updated by weekly-metrics.sh (${REWORKED_COUNT}/${TOTAL_COUNT} AI-assisted PRs) |"

  # python3, not sed: the file's placeholder row has irregular internal
  # spacing ("| TBD  |", two spaces) and the anchor line starts with a
  # markdown-italic "_" not "*" — both silently broke a sed-based version
  # of this (no error, no match, no write). Matching on the leading "|
  # TBD" token loosely, and the anchor by substring, avoids both traps.
  python3 - "${METRICS_FILE}" "${NEW_ROW}" << 'PYEOF'
import re, sys

path, new_row = sys.argv[1], sys.argv[2]
with open(path) as f:
    lines = f.readlines()

placeholder_re = re.compile(r'^\|\s*TBD\s*\|')
anchor_re = re.compile(r'This table is updated automatically')

for i, line in enumerate(lines):
    if placeholder_re.match(line):
        lines[i] = new_row + "\n"
        break
else:
    for i, line in enumerate(lines):
        if anchor_re.search(line):
            lines.insert(i, new_row + "\n")
            break
    else:
        sys.exit("Could not find the TBD placeholder row or the anchor line in " + path)

with open(path, "w") as f:
    f.writelines(lines)
PYEOF

  log "docs/METRICS.md updated."
  log "Commit the change with:"
  log "  git add docs/METRICS.md"
  log "  git commit -m 'chore(metrics): weekly rework rate update ${TODAY}'"
fi

exit "${EXIT_CODE}"
