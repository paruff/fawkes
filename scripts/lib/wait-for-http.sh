#!/usr/bin/env bash
# wait_for_http URL [SECONDS]: poll until URL answers with any HTTP status, print that
# status and return 0; after SECONDS (default 20) print 000 and return 1.
# Replaces a fixed `sleep 3` after `kubectl port-forward`, which is too short over a
# slow API server and reported a healthy service as unreachable (HTTP 000).
wait_for_http() {
  local url="$1" limit="${2:-20}" i code
  for ((i = 0; i < limit; i++)); do
    code="$(curl -s -o /dev/null -w '%{http_code}' --connect-timeout 2 "$url" 2> /dev/null || true)"
    if [[ -n "$code" && "$code" != 000 ]]; then
      echo "$code"
      return 0
    fi
    sleep 1
  done
  echo 000
  return 1
}
