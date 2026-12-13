#!/usr/bin/env bats
# The observability and security planes wait until a port-forward answers instead of sleeping a
# fixed 3 seconds (#2989). A slow API server must not make a healthy service look unreachable.
#
# kubectl, curl and sleep are stubs. curl models a slow port-forward: it refuses the first
# UP_AFTER connections, then answers like the real service. UP_AFTER=9999 is a service that never comes up.

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  export WORK="${BATS_TEST_TMPDIR}"
  mkdir -p "${WORK}/bin"
  cat > "${WORK}/bin/curl" << 'STUB'
#!/usr/bin/env bash
n=$(( $(cat "$WORK/curl-calls" 2>/dev/null || echo 0) + 1 ))
echo "$n" > "$WORK/curl-calls"
args="$*"
if (( n <= ${UP_AFTER:-4} )); then
  [[ "$args" == *" -w "* ]] && printf 000
  exit 7
fi
case "$args" in
  *"-X POST"*18080*) printf 401 ;;
  *"api/v1/query"*) echo '{"data":{"result":[{"metric":{"job":"python-fawkes-path"}}]}}' ;;
  *localhost:13133*) echo '{"status":"Server available"}' ;;
  *" -w "*) printf 200 ;;
  *) echo ok ;;
esac
STUB
  cat > "${WORK}/bin/kubectl" << 'STUB'
#!/usr/bin/env bash
case "$*" in
  *"get pods"*) echo '{"items":[{"metadata":{"name":"otel-0"},"status":{"conditions":[{"type":"Ready","status":"True"}]}}]}' ;;
  *) exit 0 ;;
esac
STUB
  printf '#!/usr/bin/env bash\nexit 0\n' > "${WORK}/bin/sleep"
  chmod +x "${WORK}/bin/curl" "${WORK}/bin/kubectl" "${WORK}/bin/sleep"
  export PATH="${WORK}/bin:${PATH}"
  cd "${BATS_TEST_TMPDIR}" || return 1
}

# has NAME STATUS: the plane recorded a check with that name and status (jq reads all input, so no SIGPIPE under pipefail).
has() {
  printf '%s\n' "${TEST_RESULTS[@]}" | jq -se --arg n "$1" --arg s "$2" 'any(.[]; .name == $n and .status == $s)' > /dev/null
}

# Sourcing a plane sets -euo pipefail and may install its own EXIT trap. Bats breaks under -u, needs -e
# to fail a test, and needs its own EXIT trap to report one, so put those back.
plane() {
  local bats_trap
  bats_trap="$(trap -p EXIT)"
  # shellcheck disable=SC1090
  source "${ROOT}/scripts/validate-golden-path-$1.sh"
  set +u
  trap - EXIT
  [[ -z "$bats_trap" ]] || eval "$bats_trap"
}

@test "Prometheus that answers on its fifth try passes" {
  export UP_AFTER=4
  plane observability
  check_prometheus_metrics || true
  has "Prometheus Reachable" PASS
}

@test "Prometheus that never answers still fails" {
  export UP_AFTER=9999
  plane observability
  check_prometheus_metrics || true
  has "Prometheus Reachable" FAIL
}

@test "OTel collector health that answers on its fifth try passes" {
  export UP_AFTER=4
  plane observability
  check_otel_collector_health || true
  has "OTel Collector Health Endpoint" PASS
}

@test "OTel collector health that never answers still fails" {
  export UP_AFTER=9999
  plane observability
  check_otel_collector_health || true
  has "OTel Collector Health Endpoint" FAIL
}

@test "smart-alerting that answers on its fifth try passes" {
  export UP_AFTER=4
  plane security
  check_smart_alerting_auth || true
  has "smart-alerting Auth Check" PASS
}

@test "smart-alerting that never answers still fails" {
  export UP_AFTER=9999
  plane security
  check_smart_alerting_auth || true
  has "smart-alerting Auth Check" FAIL
}

@test "no plane sleeps a fixed 3 seconds after a port-forward" {
  run ! grep -nE '^[[:space:]]*sleep 3$' "${ROOT}"/scripts/validate-golden-path-*.sh
}
