#!/usr/bin/env bats
# check_pods_ready in scripts/validate-golden-path-gitops.sh looks only at pods the Rollout
# owns (#2952). kubectl is stubbed and answers by label selector, so it can tell the old
# selector (app=python-fawkes-path alone) from one that names the Rollout's pod-template-hash.

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  export WORK="${BATS_TEST_TMPDIR}" REPORT_DIR="${BATS_TEST_TMPDIR}/reports"
  mkdir -p "${WORK}/bin"
  cat > "${WORK}/bin/kubectl" << 'STUB'
#!/usr/bin/env bash
# Pipeline pods carry app=python-fawkes-path too (Tekton copies the PipelineRun's labels).
# Only Rollout pods carry rollouts-pod-template-hash.
selector=""
for ((i = 1; i <= $#; i++)); do
  if [[ "${!i}" == "-l" ]]; then j=$((i + 1)); selector="${!j}"; fi
done
pod() { # name ready hash
  local hash='' ; [[ -n "$3" ]] && hash=',"rollouts-pod-template-hash":"'"$3"'"'
  printf '{"metadata":{"name":"%s","labels":{"app":"python-fawkes-path"%s}},"status":{"conditions":[{"type":"Ready","status":"%s"}]}}' "$1" "$hash" "$2"
}
items=()
case "$SCENARIO" in
  healthy)
    items+=("$(pod svc-a True abc)" "$(pod svc-b True abc)")
    for n in 1 2 3; do items+=("$(pod "pipe-$n" False '')"); done ;;
  one-not-ready)
    items+=("$(pod svc-a True abc)" "$(pod svc-b False abc)")
    items+=("$(pod pipe-1 False '')") ;;
  none)
    items+=("$(pod pipe-1 False '')") ;;
esac
out=""
for it in "${items[@]}"; do
  # A selector without the hash returns every pod with the app label, pipeline pods included.
  if [[ "$selector" == *rollouts-pod-template-hash* ]] && [[ "$it" != *rollouts-pod-template-hash* ]]; then continue; fi
  out+="${out:+,}$it"
done
printf '{"items":[%s]}' "$out"
STUB
  chmod +x "${WORK}/bin/kubectl"
  export PATH="${WORK}/bin:${PATH}"
  # shellcheck disable=SC1091
  source "${ROOT}/scripts/validate-golden-path-gitops.sh"
}

@test "2 Ready Rollout pods plus finished pipeline pods pass" {
  export SCENARIO=healthy
  check_pods_ready > "${WORK}/out"
  grep -q "2/2" "${WORK}/out"
  [ "$FAILED_TESTS" -eq 0 ]
}

@test "a Rollout pod that is not Ready fails" {
  export SCENARIO=one-not-ready
  check_pods_ready > "${WORK}/out"
  grep -q "1/2" "${WORK}/out"
  [ "$FAILED_TESTS" -eq 1 ]
}

@test "no Rollout pods fails, even when pipeline pods exist" {
  export SCENARIO=none
  run check_pods_ready
  [ "$status" -ne 0 ]
  [[ "$output" == *"No python-fawkes-path pods found"* ]]
}
