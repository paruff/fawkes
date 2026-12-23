#!/usr/bin/env bash
# scripts/board-sync.sh — suite board automation helpers
# Usage: board-sync.sh {claim|pr-ready|blocked|next|create-goal|waiting-on-me|audit} <args>
set -euo pipefail

# The suite board. It moved from the paruff user (project 7) to the uFawkes org (project 1) on 2026-12-23.
BOARD_OWNER="${BOARD_OWNER:-uFawkes}"
BOARD_NUMBER="${BOARD_NUMBER:-1}"
BOARD_TITLE="${BOARD_TITLE:-uFawkes Suite Release}"

ACTION="${1:-}"
ISSUE_URL="${2:-}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log() { echo -e "${GREEN}[board-sync]${NC} $*"; }
warn() { echo -e "${YELLOW}[board-sync]${NC} $*"; }
err() { echo -e "${RED}[board-sync]${NC} $*" >&2; }

# issue_ref <URL | owner/repo#N>  ->  prints "owner/repo N", or fails
issue_ref() {
  local ref="$1"
  if [[ "$ref" =~ ^https://github\.com/([^/]+/[^/]+)/(issues|pull)/([0-9]+)/?$ ]]; then
    echo "${BASH_REMATCH[1]} ${BASH_REMATCH[3]}"
  elif [[ "$ref" =~ ^([^/#[:space:]]+/[^/#[:space:]]+)#([0-9]+)$ ]]; then
    echo "${BASH_REMATCH[1]} ${BASH_REMATCH[2]}"
  else
    err "Not an issue URL or owner/repo#N: $ref"
    return 1
  fi
}

case "$ACTION" in
  claim)
    [[ -z "$ISSUE_URL" ]] && {
      err "Usage: board-sync.sh claim <issue-url>"
      exit 1
    }
    log "Claiming $ISSUE_URL → In Progress"
    gh project item-edit "$BOARD_NUMBER" --owner "$BOARD_OWNER" --url "$ISSUE_URL" --field Status --value "In Progress"
    ;;

  pr-ready)
    [[ -z "$ISSUE_URL" ]] && {
      err "Usage: board-sync.sh pr-ready <issue-url>"
      exit 1
    }
    log "Moving $ISSUE_URL → Needs human (PR review)"
    # One --field per call: with two, gh applies only the last one and the
    # status stays "In Progress".
    gh project item-edit "$BOARD_NUMBER" --owner "$BOARD_OWNER" --url "$ISSUE_URL" --field Status --value "Needs human"
    gh project item-edit "$BOARD_NUMBER" --owner "$BOARD_OWNER" --url "$ISSUE_URL" --field Gate --value "PR review"
    ;;

  blocked)
    # Usage: board-sync.sh blocked <issue> <blocker> [reason]
    # Each issue is a URL or owner/repo#N. The blocker becomes a native "blocked by" link
    # (the issue's Relationships panel), then the card goes back to Backlog. The link is made
    # first, so a failed link leaves the card where it was (#2990, #3264).
    BLOCKER="${3:-}"
    REASON="${4:-}"
    [[ -z "$ISSUE_URL" || -z "$BLOCKER" ]] && {
      err "Usage: board-sync.sh blocked <issue> <blocker> [reason]  (URL or owner/repo#N)"
      exit 1
    }
    I_REF=$(issue_ref "$ISSUE_URL") || exit 1
    B_REF=$(issue_ref "$BLOCKER") || exit 1
    read -r I_REPO I_NUM <<< "$I_REF"
    read -r B_REPO B_NUM <<< "$B_REF"
    ISSUE_URL="https://github.com/$I_REPO/issues/$I_NUM"
    log "Blocking $I_REPO#$I_NUM by $B_REPO#$B_NUM"
    # The dependencies API takes the blocker's REST id, not its number.
    BLOCKER_ID=$(gh api "repos/$B_REPO/issues/$B_NUM" --jq .id)
    gh api -X POST "repos/$I_REPO/issues/$I_NUM/dependencies/blocked_by" -F "issue_id=$BLOCKER_ID" > /dev/null
    if [[ -n "$REASON" ]]; then
      gh issue comment "$ISSUE_URL" --body "Blocked by $B_REPO#$B_NUM: $REASON"
    fi
    gh project item-edit "$BOARD_NUMBER" --owner "$BOARD_OWNER" --url "$ISSUE_URL" --field Status --value "Backlog"
    ;;

  next)
    LABEL="${ROUTING_LABEL:-opencode}"
    log "Next claimable item for label: $LABEL"
    gh project item-list "$BOARD_NUMBER" --owner "$BOARD_OWNER" --limit 300 \
      --query "status:\"Ready for agent\" is:open label:$LABEL" \
      --format json --jq '.items | sort_by(.priority // "P9", .content.number) | .[:1][] | "\(.content.repository)#\(.content.number) \(.title)"'
    ;;

  create-goal)
    # Usage: board-sync.sh create-goal "Goal title" "plan.md row ref" "AC text" "route label" "priority"
    TITLE="${2:-}"
    ROW_REF="${3:-}"
    AC="${4:-}"
    ROUTE="${5:-}"
    PRI="${6:-P0}"

    [[ -z "$TITLE" || -z "$ROW_REF" || -z "$AC" || -z "$ROUTE" ]] && {
      err "Usage: board-sync.sh create-goal \"Goal title\" \"plan.md row\" \"AC\" \"route\" \"P0\""
      exit 1
    }

    log "Creating goal issue: $TITLE"
    gh issue create --repo paruff/fawkes \
      --title "Goal: $TITLE" \
      --body "**Traces to:** \`$ROW_REF\`

## Acceptance Criteria
- $AC

## Route
$ROUTE" \
      --label "goal,$ROUTE" \
      --project "$BOARD_TITLE" --project-field "Release=fawkes Alpha" --project-field "Priority=$PRI"
    ;;

  waiting-on-me)
    log "Items waiting on me (Needs human, assignee:@me)"
    gh project item-list "$BOARD_NUMBER" --owner "$BOARD_OWNER" --limit 300 \
      --query 'status:"Needs human" is:open assignee:@me' \
      --format json --jq '.items[] | "\(.gate // "-")\t\(.content.repository)#\(.content.number) \(.title)"'
    ;;

  audit)
    log "Weekly audit: PRD Goals ↔ suite board"
    echo "=== PRD Goals (from docs/prd/active.md) ==="
    grep -A 20 "Goals (next 30 days):" docs/prd/active.md | grep -E "^\s*[0-9]+\." || echo "No numbered goals found"

    echo -e "\n=== suite board Goal Issues (fawkes Alpha) ==="
    gh project item-list "$BOARD_NUMBER" --owner "$BOARD_OWNER" --limit 300 \
      --query 'field:"Release"="fawkes Alpha" is:open label:goal' \
      --format json --jq '.items[] | "\(.priority // "-")\t\(.status)\t\(.content.repository)#\(.content.number) \(.title)"'

    echo -e "\n=== Drift Check ==="
    echo "Check: PRD goals without matching suite board items"
    echo "Check: suite board items without PRD goal reference"
    echo "Check: Priority mismatches"
    echo "Check: Status mismatches (In Progress > 7 days no commit)"
    ;;

  *)
    cat << EOF
Usage: board-sync.sh {claim|pr-ready|blocked|next|create-goal|waiting-on-me|audit} <args>

Commands:
  claim <issue-url>                    Move issue to "In Progress"
  pr-ready <issue-url>                 Move issue to "Needs human" + Gate "PR review"
  blocked <issue> <blocker> [reason]   Link <blocker> as "blocked by", move issue to "Backlog"
  next                                 Show next claimable item for \$ROUTING_LABEL (default: opencode)
  create-goal "Title" "ref" "AC" "route" "P0"  Create goal issue from plan.md row
  waiting-on-me                        Show items waiting on you (Needs human)
  audit                                Weekly PRD ↔ suite board drift check

Environment:
  ROUTING_LABEL    Your routing label (default: opencode)
EOF
    exit 1
    ;;
esac
