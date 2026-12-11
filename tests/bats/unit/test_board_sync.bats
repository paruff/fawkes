#!/usr/bin/env bats
# scripts/board-sync.sh blocked: the reason is a comment, posted before the move (#2990).
# gh is stubbed; the real one is never called.

bats_require_minimum_version 1.5.0

setup() {
  SCRIPT="${BATS_TEST_DIRNAME}/../../../scripts/board-sync.sh"
  export URL="https://github.com/paruff/fawkes/issues/1"
  export LOG="${BATS_TEST_TMPDIR}/gh.log"
  mkdir -p "${BATS_TEST_TMPDIR}/bin"
  cat > "${BATS_TEST_TMPDIR}/bin/gh" << 'STUB'
#!/usr/bin/env bash
echo "$*" >> "$LOG"
[[ "$1 $2" == "issue comment" && -n "${GH_COMMENT_FAIL:-}" ]] && exit 1
exit 0
STUB
  chmod +x "${BATS_TEST_TMPDIR}/bin/gh"
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
}

@test "the reason is posted as a comment before the card moves" {
  run "$SCRIPT" blocked "$URL" "no cluster"
  [ "$status" -eq 0 ]
  [ "$(sed -n '1p' "$LOG")" = "issue comment $URL --body Blocked: no cluster" ]
  [[ "$(sed -n '2p' "$LOG")" == *"project item-edit"*"Blocked"* ]]
}

@test "no comment means no move" {
  GH_COMMENT_FAIL=1 run "$SCRIPT" blocked "$URL" "no cluster"
  [ "$status" -ne 0 ]
  ! grep -q "project item-edit" "$LOG"
}
