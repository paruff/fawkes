#!/usr/bin/env bats
# scripts/board-sync.sh blocked: a native "blocked by" link, then the card goes to Backlog (#3264).
# The link is made before the move, so a card never moves without one (the #2990 rule).
# gh is stubbed; the real one is never called.

bats_require_minimum_version 1.5.0

setup() {
  SCRIPT="${BATS_TEST_DIRNAME}/../../../scripts/board-sync.sh"
  export URL="https://github.com/paruff/fawkes/issues/1"
  export BLOCKER="https://github.com/paruff/uFawkesObs/issues/42"
  export LOG="${BATS_TEST_TMPDIR}/gh.log"
  mkdir -p "${BATS_TEST_TMPDIR}/bin"
  cat > "${BATS_TEST_TMPDIR}/bin/gh" << 'STUB'
#!/usr/bin/env bash
echo "$*" >> "$LOG"
# The blocker's REST id, looked up by number.
if [[ "$*" == "api repos/paruff/uFawkesObs/issues/42 --jq .id" ]]; then
  echo 4242
  exit 0
fi
[[ "$*" == *"dependencies/blocked_by"* && -n "${GH_LINK_FAIL:-}" ]] && exit 1
[[ "$1 $2" == "issue comment" && -n "${GH_COMMENT_FAIL:-}" ]] && exit 1
exit 0
STUB
  chmod +x "${BATS_TEST_TMPDIR}/bin/gh"
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
}

@test "the blocker is linked as a native blocked-by dependency" {
  run "$SCRIPT" blocked "$URL" "$BLOCKER"
  [ "$status" -eq 0 ]
  grep -qx "api repos/paruff/uFawkesObs/issues/42 --jq .id" "$LOG"
  grep -qx "api -X POST repos/paruff/fawkes/issues/1/dependencies/blocked_by -F issue_id=4242" "$LOG"
}

@test "the card moves to Backlog, never Blocked, and only after the link" {
  run "$SCRIPT" blocked "$URL" "$BLOCKER"
  [ "$status" -eq 0 ]
  [ "$(tail -n 1 "$LOG")" = "project item-edit 1 --owner uFawkes --url $URL --field Status --value Backlog" ]
  link_line=$(grep -n "dependencies/blocked_by" "$LOG" | cut -d: -f1)
  move_line=$(grep -n "project item-edit" "$LOG" | cut -d: -f1)
  [ "$link_line" -lt "$move_line" ]
  run ! grep -q -- "--value Blocked" "$LOG"
}

@test "the board is the org board by default and can be set with BOARD_OWNER and BOARD_NUMBER" {
  BOARD_OWNER=acme BOARD_NUMBER=9 run "$SCRIPT" blocked "$URL" "$BLOCKER"
  [ "$status" -eq 0 ]
  [ "$(tail -n 1 "$LOG")" = "project item-edit 9 --owner acme --url $URL --field Status --value Backlog" ]
}

@test "no link means no move" {
  GH_LINK_FAIL=1 run "$SCRIPT" blocked "$URL" "$BLOCKER"
  [ "$status" -ne 0 ]
  run ! grep -q "project item-edit" "$LOG"
}

@test "a reason, when given, is posted as a comment before the card moves" {
  run "$SCRIPT" blocked "$URL" "$BLOCKER" "needs the Obs 1.0 collector"
  [ "$status" -eq 0 ]
  grep -qx "issue comment $URL --body Blocked by paruff/uFawkesObs#42: needs the Obs 1.0 collector" "$LOG"
  comment_line=$(grep -n "issue comment" "$LOG" | cut -d: -f1)
  move_line=$(grep -n "project item-edit" "$LOG" | cut -d: -f1)
  [ "$comment_line" -lt "$move_line" ]
}

@test "no reason means no comment" {
  run "$SCRIPT" blocked "$URL" "$BLOCKER"
  [ "$status" -eq 0 ]
  run ! grep -q "issue comment" "$LOG"
}

@test "a failed comment stops the move" {
  GH_COMMENT_FAIL=1 run "$SCRIPT" blocked "$URL" "$BLOCKER" "no cluster"
  [ "$status" -ne 0 ]
  run ! grep -q "project item-edit" "$LOG"
}

@test "both issues can be given as owner/repo#N" {
  run "$SCRIPT" blocked "paruff/fawkes#1" "paruff/uFawkesObs#42"
  [ "$status" -eq 0 ]
  grep -qx "api -X POST repos/paruff/fawkes/issues/1/dependencies/blocked_by -F issue_id=4242" "$LOG"
  grep -qx "project item-edit 1 --owner uFawkes --url $URL --field Status --value Backlog" "$LOG"
}

@test "a missing blocker is a usage error and calls nothing" {
  run "$SCRIPT" blocked "$URL"
  [ "$status" -ne 0 ]
  [[ "$output" == *"Usage: board-sync.sh blocked"* ]]
  [ ! -s "$LOG" ]
}

@test "an issue that is not a URL or owner/repo#N is refused" {
  run "$SCRIPT" blocked "$URL" "not-an-issue"
  [ "$status" -ne 0 ]
  run ! grep -q "dependencies/blocked_by" "$LOG"
}
