#!/usr/bin/env bats
# Regression: created secret writes must be create-only (audit 2026-12-18).

setup() {
  REPO_ROOT="$(cd "$BATS_TEST_DIRNAME/../../.." && pwd)"
  source "$REPO_ROOT/scripts/lib/openbao.sh"
  TMP="${BATS_TEST_TMPDIR:-${BATS_TMPDIR}}"
}

@test "created secret writes pass -cas=0 to bao kv put" {
  in_bao() { printf '%s' "$1" > "$TMP/seen-create"; }
  writer_token() { echo token; }
  bao_put fawkes/x '{"a":"b"}' 0
  grep -q 'kv put -mount=secret -cas=0 fawkes/x -' "$TMP/seen-create"
}

@test "plain bao_put stays unconditional for the copy path" {
  in_bao() { printf '%s' "$1" > "$TMP/seen-copy"; }
  writer_token() { echo token; }
  bao_put fawkes/x '{"a":"b"}'
  ! grep -q -- '-cas=' "$TMP/seen-copy"
}
