#!/usr/bin/env bats
# scripts/board-sync.sh blocked: the blocker becomes a native blocked-by link, made
# before the card moves (#2990). The board has no Blocked status: the card goes back
# to Backlog and the link marks it blocked until the blocker closes.
# gh is stubbed; the real one is never called.

bats_require_minimum_version 1.5.0

setup() {
  SCRIPT="${BATS_TEST_DIRNAME}/../../../scripts/board-sync.sh"
  export URL="https://github.com/paruff/fawkes/issues/1"
  export BLOCKER="https://github.com/paruff/uFawkes.dev/issues/7"
  export LOG="${BATS_TEST_TMPDIR}/gh.log"
  mkdir -p "${BATS_TEST_TMPDIR}/bin"
  cat > "${BATS_TEST_TMPDIR}/bin/gh" << 'STUB'
#!/usr/bin/env bash
echo "$*" >> "$LOG"
[[ "$*" == "api repos/paruff/uFawkes.dev/issues/7 --jq .id" ]] && echo 4242
[[ "$*" == *"dependencies/blocked_by"* && -n "${GH_LINK_FAIL:-}" ]] && exit 1
exit 0
STUB
  chmod +x "${BATS_TEST_TMPDIR}/bin/gh"
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
}

@test "the blocker is linked natively before the card moves back to Backlog" {
  run "$SCRIPT" blocked "$URL" "$BLOCKER"
  [ "$status" -eq 0 ]
  grep -q "api -X POST repos/paruff/fawkes/issues/1/dependencies/blocked_by -F issue_id=4242" "$LOG"
  link=$(grep -n "dependencies/blocked_by" "$LOG" | cut -d: -f1)
  move=$(grep -n "project item-edit" "$LOG" | cut -d: -f1)
  [ "$link" -lt "$move" ]
  [[ "$(sed -n "${move}p" "$LOG")" == *"--field Status --value Backlog" ]]
}

@test "no blocker URL means no change" {
  run "$SCRIPT" blocked "$URL"
  [ "$status" -ne 0 ]
  [ ! -s "$LOG" ]
}

@test "no link means no move" {
  GH_LINK_FAIL=1 run "$SCRIPT" blocked "$URL" "$BLOCKER"
  [ "$status" -ne 0 ]
  ! grep -q "project item-edit" "$LOG"
}
