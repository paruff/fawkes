#!/usr/bin/env bash
# scripts/weekly-audit.sh — Weekly drift detection & correction
# Run at sprint boundary to reconcile PRD ↔ suite board ↔ Feature Plans
set -euo pipefail

# The suite board. It moved from the paruff user (project 7) to the uFawkes org (project 1) on 2026-12-23.
BOARD_OWNER="${BOARD_OWNER:-uFawkes}"
BOARD_NUMBER="${BOARD_NUMBER:-1}"
BOARD_TITLE="${BOARD_TITLE:-uFawkes Suite Release}"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() { echo -e "${BLUE}[weekly-audit]${NC} $*"; }
ok() { echo -e "${GREEN}  ✓${NC} $*"; }
warn() { echo -e "${YELLOW}  ⚠${NC} $*"; }
err() { echo -e "${RED}  ✗${NC} $*"; }

echo "========================================="
echo "  WEEKLY PLANNING AUDIT — $(date '+%Y-%m-%d')"
echo "========================================="
echo

# 1. Verify PRD exists and has traceability header
log "1. PRD Traceability Check"
if [[ -f "docs/prd/active.md" ]]; then
  ok "docs/prd/active.md exists"
  if grep -q "Traces to:" docs/prd/active.md; then
    ok "PRD has 'Traces to' header"
    grep "Traces to:" docs/prd/active.md | sed 's/^/    /'
  else
    warn "PRD missing 'Traces to' header"
  fi
  if grep -q "Today's Outcome" docs/prd/active.md; then
    ok "PRD has 'Today's Outcome' section"
  else
    warn "PRD missing 'Today's Outcome' section"
  fi
  if grep -q "Learning Log" docs/prd/active.md; then
    ok "PRD has 'Learning Log' section"
  else
    warn "PRD missing 'Learning Log' section"
  fi
else
  err "docs/prd/active.md NOT FOUND"
fi
echo

# 2. PRD Goals → suite board Goal Issues
log "2. PRD Goals ↔ suite board Goal Issues"
PRD_GOALS=$(grep -A 30 "Goals (next 30 days):" docs/prd/active.md | grep -E "^\s*[0-9]+\." | wc -l)
log "  PRD lists $PRD_GOALS numbered goals"

BOARD_GOALS=$(gh project item-list "$BOARD_NUMBER" --owner "$BOARD_OWNER" --limit 300 \
  --query 'field:"Release"="fawkes Alpha" is:open label:goal' \
  --format json --jq '.items | length' 2> /dev/null || echo "0")
log "  suite board has $BOARD_GOALS goal issues (fawkes Alpha)"

if [[ "$PRD_GOALS" -eq "$BOARD_GOALS" ]]; then
  ok "Goal count matches: $PRD_GOALS = $BOARD_GOALS"
else
  warn "Goal count MISMATCH: PRD=$PRD_GOALS vs Board=$BOARD_GOALS"
fi

# List board goals for manual verification
echo "  suite board Goal Issues:"
gh project item-list "$BOARD_NUMBER" --owner "$BOARD_OWNER" --limit 300 \
  --query 'field:"Release"="fawkes Alpha" is:open label:goal' \
  --format json --jq '.items[] | "    \(.priority // "-") \(.status) #\(.content.number) \(.title)"' 2> /dev/null || echo "    (none or API error)"
echo

# 3. Feature Plans → suite board Sub-Issues
log "3. Feature Plans ↔ suite board Sub-Issues"
for feature_dir in docs/ai-sdlc/*/; do
  [[ -d "$feature_dir" ]] || continue
  feature=$(basename "$feature_dir")
  plan_file="${feature_dir}plan.md"
  if [[ -f "$plan_file" ]]; then
    PLAN_GOALS=$(grep -c "^| [0-9]" "$plan_file" 2> /dev/null || echo 0)
    PLAN_GOALS=${PLAN_GOALS//[^0-9]/}
    if [[ -n "$PLAN_GOALS" && "$PLAN_GOALS" -gt 0 ]]; then
      log "  $feature: $PLAN_GOALS goals in plan.md"
      # Check if epic issue exists and has sub-issues
      EPIC=$(grep -E "Epic: #([0-9]+)" "$plan_file" | head -1 | sed 's/.*#\([0-9]*\).*/\1/')
      if [[ -n "$EPIC" && "$EPIC" =~ ^[0-9]+$ ]]; then
        SUB_COUNT=$(gh issue list --repo paruff/fawkes --search "parent:$EPIC" --json number --jq 'length' 2> /dev/null || echo 0)
        SUB_COUNT=${SUB_COUNT//[^0-9]/}
        log "    Epic #$EPIC has $SUB_COUNT sub-issues"
      fi
    fi
  fi
done
echo

# 4. In Progress Items > 7 Days (Stale)
log "4. Stale In Progress Items (>7 days no activity)"
gh project item-list "$BOARD_NUMBER" --owner "$BOARD_OWNER" --limit 300 \
  --query 'status:"In Progress" is:open' \
  --format json --jq '.items[] | "\(.content.updatedAt)\t\(.content.repository)#\(.content.number) \(.content.title)"' 2> /dev/null | while IFS=$'\t' read -r updated item; do
    # Simple check: if updatedAt is old (this is approximate)
    echo "  $updated  $item"
  done
echo

# 5. Feature Plan Completeness (intent→spec→plan)
log "5. Feature Plan Completeness (intent.md → spec.md → plan.md)"
for feature_dir in docs/ai-sdlc/*/; do
  [[ -d "$feature_dir" ]] || continue
  feature=$(basename "$feature_dir")
  intent="${feature_dir}intent.md"
  spec="${feature_dir}spec.md"
  plan="${feature_dir}plan.md"

  has_intent=0
  has_spec=0
  has_plan=0
  [[ -f "$intent" ]] && has_intent=1
  [[ -f "$spec" ]] && has_spec=1
  [[ -f "$plan" ]] && has_plan=1

  if [[ $has_intent -eq 1 && $has_spec -eq 1 && $has_plan -eq 1 ]]; then
    ok "$feature: intent ✓ spec ✓ plan ✓"
  elif [[ $has_intent -eq 1 && $has_spec -eq 0 && $has_plan -eq 1 ]]; then
    warn "$feature: intent ✓ spec ✗ plan ✓  — MISSING SPEC (drift)"
  elif [[ $has_intent -eq 1 && $has_spec -eq 1 && $has_plan -eq 0 ]]; then
    warn "$feature: intent ✓ spec ✓ plan ✗  — MISSING PLAN"
  elif [[ $has_intent -eq 1 && $has_spec -eq 0 && $has_plan -eq 0 ]]; then
    warn "$feature: intent ✓ spec ✗ plan ✗  — EARLY STAGE"
  else
    echo "  $feature: unknown state"
  fi
done
echo

# 6. Suite Plan Alignment
log "6. Suite Plan Alignment (uFawkes.dev Phase 6)"
echo "  Current suite phase: Phase 6 — fawkes Alpha (gate: AC-FAWKES-01..04)"
echo "  PRD should trace to: uFawkes.dev/VISION.md → suite-release plan Phase 6"
grep "Traces to:" docs/prd/active.md | sed 's/^/  /'
echo

# 7. Archived Docs Check
log "7. Archived Docs (Should Not Be Updated)"
for f in VISION.md MILESTONES.md EXECUTION_QUEUE.md plan-for-the-day.md; do
  if [[ -f "$f" ]] && grep -q "ARCHIVED" "$f"; then
    ok "$f has archive notice"
  elif [[ -f "$f" ]]; then
    warn "$f exists but missing archive notice"
  fi
done
echo

# 8. Artifact Chain CI Gate
log "8. Artifact Chain CI Gate"
if [[ -f ".github/workflows/artifact-chain.yml" ]]; then
  ok "artifact-chain.yml workflow exists"
else
  warn "artifact-chain.yml NOT FOUND — PRs won't enforce chain"
fi
echo

echo "========================================="
echo "  AUDIT COMPLETE"
echo "========================================="
echo
echo "Next steps:"
echo "  1. Fix any MISMATCH or DRIFT items above"
echo "  2. Update PRD goals if priorities shifted"
echo "  3. Create missing suite board goal issues: ./scripts/board-sync.sh create-goal ..."
echo "  4. Close stale In Progress items or add activity"
echo "  5. Complete missing spec.md for features with plan but no spec"
