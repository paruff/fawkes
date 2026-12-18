#!/usr/bin/env bash
# scripts/board-sync.sh — Project #7 automation helpers
# Usage: board-sync.sh {claim|pr-ready|blocked|next|create-goal} <args>
set -euo pipefail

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

case "$ACTION" in
  claim)
    [[ -z "$ISSUE_URL" ]] && {
      err "Usage: board-sync.sh claim <issue-url>"
      exit 1
    }
    log "Claiming $ISSUE_URL → In Progress"
    gh project item-edit 7 --owner paruff --url "$ISSUE_URL" --field Status --value "In Progress"
    ;;

  pr-ready)
    [[ -z "$ISSUE_URL" ]] && {
      err "Usage: board-sync.sh pr-ready <issue-url>"
      exit 1
    }
    log "Moving $ISSUE_URL → Needs human (PR review)"
    # One --field per call: with two, gh applies only the last one and the
    # status stays "In Progress".
    gh project item-edit 7 --owner paruff --url "$ISSUE_URL" --field Status --value "Needs human"
    gh project item-edit 7 --owner paruff --url "$ISSUE_URL" --field Gate --value "PR review"
    ;;

  blocked)
    # The board has no Blocked status: a native blocked-by link marks the issue
    # (search is:blocked) and clears itself when the blocker closes.
    BLOCKER_URL="${3:-}"
    issue_path='^https://github\.com/([^/]+/[^/]+)/issues/([0-9]+)$'
    usage() {
      err "Usage: board-sync.sh blocked <issue-url> <blocker-issue-url>"
      exit 1
    }
    [[ "$ISSUE_URL" =~ $issue_path ]] || usage
    ISSUE_API="repos/${BASH_REMATCH[1]}/issues/${BASH_REMATCH[2]}"
    [[ "$BLOCKER_URL" =~ $issue_path ]] || usage
    BLOCKER_ID=$(gh api "repos/${BASH_REMATCH[1]}/issues/${BASH_REMATCH[2]}" --jq .id) || {
      err "Could not read blocker $BLOCKER_URL"
      exit 1
    }
    log "Linking $ISSUE_URL as blocked by $BLOCKER_URL → Backlog"
    gh api -X POST "$ISSUE_API/dependencies/blocked_by" -F "issue_id=$BLOCKER_ID" > /dev/null
    gh project item-edit 7 --owner paruff --url "$ISSUE_URL" --field Status --value "Backlog"
    ;;

  next)
    LABEL="${ROUTING_LABEL:-opencode}"
    log "Next claimable item for label: $LABEL"
    gh project item-list 7 --owner paruff --limit 300 \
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
      --project 7 --project-field "Release=fawkes Alpha" --project-field "Priority=$PRI"
    ;;

  waiting-on-me)
    log "Items waiting on me (Needs human, assignee:@me)"
    gh project item-list 7 --owner paruff --limit 300 \
      --query 'status:"Needs human" is:open assignee:@me' \
      --format json --jq '.items[] | "\(.gate // "-")\t\(.content.repository)#\(.content.number) \(.title)"'
    ;;

  audit)
    log "Weekly audit: PRD Goals ↔ Project #7"
    echo "=== PRD Goals (from docs/prd/active.md) ==="
    grep -A 20 "Goals (next 30 days):" docs/prd/active.md | grep -E "^\s*[0-9]+\." || echo "No numbered goals found"

    echo -e "\n=== Project #7 Goal Issues (fawkes Alpha) ==="
    gh project item-list 7 --owner paruff --limit 300 \
      --query 'field:"Release"="fawkes Alpha" is:open label:goal' \
      --format json --jq '.items[] | "\(.priority // "-")\t\(.status)\t\(.content.repository)#\(.content.number) \(.title)"'

    echo -e "\n=== Drift Check ==="
    echo "Check: PRD goals without matching Project #7 items"
    echo "Check: Project #7 items without PRD goal reference"
    echo "Check: Priority mismatches"
    echo "Check: Status mismatches (In Progress > 7 days no commit)"
    ;;

  *)
    cat << EOF
Usage: board-sync.sh {claim|pr-ready|blocked|next|create-goal|waiting-on-me|audit} <args>

Commands:
  claim <issue-url>                    Move issue to "In Progress"
  pr-ready <issue-url>                 Move issue to "Needs human" + Gate "PR review"
  blocked <issue-url> <blocker-url>    Link a native blocked-by, move issue to "Backlog"
  next                                 Show next claimable item for \$ROUTING_LABEL (default: opencode)
  create-goal "Title" "ref" "AC" "route" "P0"  Create goal issue from plan.md row
  waiting-on-me                        Show items waiting on you (Needs human)
  audit                                Weekly PRD ↔ Project #7 drift check

Environment:
  ROUTING_LABEL    Your routing label (default: opencode)
EOF
    exit 1
    ;;
esac
