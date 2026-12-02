#!/usr/bin/env bats
# scripts/lib/wait-for-http.sh: waits for a port-forward that is slow to come up, instead of a fixed sleep.

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  # shellcheck source=/dev/null
  source "$ROOT/scripts/lib/wait-for-http.sh"
  PORT=$((20000 + RANDOM % 20000))
}

teardown() { [[ -z "${SRV:-}" ]] || kill "$SRV" 2> /dev/null || true; }

@test "returns the status of a server that starts late (the slow port-forward case)" {
  (sleep 2 && cd "$BATS_TEST_TMPDIR" && exec python3 -m http.server "$PORT" --bind 127.0.0.1 > /dev/null 2>&1) &
  SRV=$!
  run wait_for_http "http://127.0.0.1:$PORT/" 15
  [ "$status" -eq 0 ]
  [ "$output" = "200" ]
}

@test "gives up with 000 and a failing status when nothing ever listens" {
  run wait_for_http "http://127.0.0.1:$PORT/" 2
  [ "$status" -ne 0 ]
  [ "$output" = "000" ]
}

@test "a non-200 answer still counts as reachable" {
  (cd "$BATS_TEST_TMPDIR" && exec python3 -m http.server "$PORT" --bind 127.0.0.1 > /dev/null 2>&1) &
  SRV=$!
  run wait_for_http "http://127.0.0.1:$PORT/does-not-exist" 10
  [ "$status" -eq 0 ]
  [ "$output" = "404" ]
}
