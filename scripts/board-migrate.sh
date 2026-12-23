#!/usr/bin/env bash
# scripts/board-migrate.sh — copy the cards of the old suite board into the org board.
# GitHub has no transfer for Project v2: `gh project copy` copies fields, views and workflows but not issues or
# pull requests, so this adds them and sets Release, Priority, Gate and Status from the old board.
#
# Usage: board-migrate.sh {dry-run|apply|verify}
# Env:   OLD_OWNER=paruff OLD_NUMBER=7 NEW_OWNER=uFawkes NEW_NUMBER=1
#        QUOTA_FLOOR=300     stop (exit 75) when the GraphQL quota left is below this; run again after the reset
#        WORKFLOW_SETTLE=60  seconds to wait before setting Status
#
# The old board is only read. Re-running is safe: cards already on the new board are skipped, and a field is set
# only when it differs. Status is set last: the copied "Item added to project" workflow sets Status on every add
# and would overwrite it (docs/ai-sdlc/project-board-to-org/plan.md).
set -euo pipefail

OLD_OWNER="${OLD_OWNER:-paruff}"
OLD_NUMBER="${OLD_NUMBER:-7}"
NEW_OWNER="${NEW_OWNER:-uFawkes}"
NEW_NUMBER="${NEW_NUMBER:-1}"
QUOTA_FLOOR="${QUOTA_FLOOR:-300}"
WORKFLOW_SETTLE="${WORKFLOW_SETTLE:-60}"
ACTION="${1:-}"

log() { echo "[board-migrate] $*"; }
warn() { echo "[board-migrate] $*" >&2; }
err() { echo "[board-migrate] $*" >&2; }

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
MUTATIONS=0
FAILED=0
SKIPPED=0

# A trimmed copy of a board's cards: the card id, the URL of its issue or PR, and the four field values.
fetch_items() {
  gh project item-list "$1" --owner "$2" --limit 1000 --format json \
    | jq '[.items[] | {id, url: .content.url, status, release, priority, gate}]'
}

refresh_new() { fetch_items "$NEW_NUMBER" "$NEW_OWNER" > "$work/new.json"; }

# Rows for the cards in the old board: "ADD url" for one missing from the new board, and
# "SET url card-id Field value" for each of the given fields whose value differs there.
# The fields go in a tab-free row, so `read` keeps an empty column from collapsing.
rows() {
  jq -n -r --slurpfile o "$work/old.json" --slurpfile n "$work/new.json" --argjson fields "$1" '
    ($n[0] | map(select(.url != null) | {key: .url, value: .}) | from_entries) as $have
    | $o[0][] | select(.url != null) | . as $c | $have[$c.url] as $m
    | if $m == null then ["ADD", $c.url]
      else $fields[] as $f
        | ($c[($f | ascii_downcase)] // "") as $want
        | ($m[($f | ascii_downcase)] // "") as $now
        | select($want != "" and $want != $now)
        | ["SET", $c.url, $m.id, $f, $want] end
    | @tsv'
}

# Ask GraphQL itself. The REST rate_limit endpoint lags the real GraphQL budget: it reported 1754 left when 70 were.
check_quota() {
  local left reset
  read -r left reset < <(gh api graphql -f query='{rateLimit{remaining resetAt}}' --jq '"\(.data.rateLimit.remaining) \(.data.rateLimit.resetAt)"')
  if ((left < QUOTA_FLOOR)); then
    err "GraphQL quota is ${left}, under the floor of ${QUOTA_FLOOR}. It resets at ${reset}. Run again then."
    exit 75
  fi
}

# Count a mutation and look at the quota before every 20th.
tick() {
  if ((MUTATIONS % 20 == 0)); then check_quota; fi
  MUTATIONS=$((MUTATIONS + 1))
}

set_field() { # card-id Field value url
  local fid oid
  fid="$(jq -r --arg f "$2" '[.fields[] | select(.name == $f) | .id][0] // empty' "$work/fields.json")"
  oid="$(jq -r --arg f "$2" --arg v "$3" '[.fields[] | select(.name == $f) | .options[]? | select(.name == $v) | .id][0] // empty' "$work/fields.json")"
  if [[ -z "$fid" || -z "$oid" ]]; then
    warn "no option $2=$3 on the new board: $4 keeps no $2 until the option is added"
    SKIPPED=$((SKIPPED + 1))
    return 0
  fi
  tick
  if ! gh project item-edit --id "$1" --project-id "$PROJECT_ID" --field-id "$fid" --single-select-option-id "$oid" > /dev/null; then
    warn "could not set $2=$3 on $4"
    FAILED=$((FAILED + 1))
  fi
}

load_old() {
  fetch_items "$OLD_NUMBER" "$OLD_OWNER" > "$work/old.json"
  jq -r '.[] | select(.url == null) | .id' "$work/old.json" | while read -r id; do
    warn "card $id has no URL (a draft issue?): not migrated"
  done
}

apply_fields() { # JSON list of field names
  local kind url id field want
  while IFS=$'\t' read -r kind url id field want; do
    if [[ "$kind" == "SET" ]]; then set_field "$id" "$field" "$want" "$url"; fi
  done < <(rows "$1")
}

do_apply() {
  local kind url
  check_quota
  load_old
  PROJECT_ID="$(gh project view "$NEW_NUMBER" --owner "$NEW_OWNER" --format json | jq -r .id)"
  gh project field-list "$NEW_NUMBER" --owner "$NEW_OWNER" --format json > "$work/fields.json"
  refresh_new

  while IFS=$'\t' read -r kind url; do
    [[ "$kind" == "ADD" ]] || continue
    tick
    log "adding $url"
    gh project item-add "$NEW_NUMBER" --owner "$NEW_OWNER" --url "$url" > /dev/null || {
      warn "could not add $url"
      FAILED=$((FAILED + 1))
    }
  done < <(rows '[]')

  refresh_new
  apply_fields '["Release","Priority","Gate"]'

  # Last, after the board's workflows have had their say on the new cards.
  if ((WORKFLOW_SETTLE > 0)); then sleep "$WORKFLOW_SETTLE"; fi
  refresh_new
  apply_fields '["Status"]'

  log "done: ${MUTATIONS} changes, ${SKIPPED} values with no option on the new board, ${FAILED} failures. Run verify."
  ((FAILED == 0)) || exit 1
}

do_dry_run() {
  local kind url id field want adds=0 sets=0
  check_quota
  load_old
  refresh_new
  while IFS=$'\t' read -r kind url id field want; do
    if [[ "$kind" == "ADD" ]]; then
      adds=$((adds + 1))
      echo "would add $url"
      jq -r --arg u "$url" '.[] | select(.url == $u) | to_entries[] | select(.key != "id" and .key != "url" and .value != null) | "  would set \(.key)=\(.value)"' "$work/old.json"
    else
      sets=$((sets + 1))
      echo "would set $field=$want on $url"
    fi
  done < <(rows '["Release","Priority","Gate","Status"]')
  log "dry run: ${adds} cards to add, ${sets} values to set on cards already there. Nothing was changed."
}

# One line per field value, and the total, for the cards that have a URL.
summary() {
  jq -r '[.[] | select(.url != null)] as $c
    | "total \($c | length)",
      (["status","release","priority","gate"][] as $k
        | $c | map(select(.[$k] != null)) | group_by(.[$k])[] | "\($k)=\(.[0][$k]) \(length)")' "$1" | sort
}

do_verify() {
  check_quota
  load_old
  refresh_new
  summary "$work/old.json" > "$work/old.sum"
  summary "$work/new.json" > "$work/new.sum"
  if diff -u "$work/old.sum" "$work/new.sum" > "$work/diff.txt"; then
    log "the boards agree: $(sed -n 's/^total //p' "$work/new.sum") cards, and every Status, Release, Priority and Gate count"
  else
    err "the boards differ (- old, + new):"
    cat "$work/diff.txt" >&2
    exit 1
  fi
}

case "$ACTION" in
  dry-run) do_dry_run ;;
  apply) do_apply ;;
  verify) do_verify ;;
  *)
    err "Usage: board-migrate.sh {dry-run|apply|verify}"
    exit 2
    ;;
esac
