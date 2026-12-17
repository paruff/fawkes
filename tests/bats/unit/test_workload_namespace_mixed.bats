#!/usr/bin/env bats
# Planes that mix the golden-path workload with platform services (#3053): python-fawkes-path is read in the
# workload namespace (WORKLOAD_NAMESPACE, default staging); platform services (smart-alerting, dora-metrics) stay in
# NAMESPACE (fawkes).

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  export WORK="${BATS_TEST_TMPDIR}" REPORT_DIR="${BATS_TEST_TMPDIR}/reports"
  mkdir -p "${WORK}/bin" "${WORK}/reports"
  # kubectl records its arguments and answers with an empty pod template; the planes record FAILs, which is fine here.
  printf '#!/usr/bin/env bash\necho "$*" >> "$WORK/kubectl.log"\necho "{\\"spec\\":{\\"template\\":{\\"spec\\":{\\"containers\\":[]}}}}"\n' > "${WORK}/bin/kubectl"
  for t in gh cosign curl; do printf '#!/usr/bin/env bash\nexit 1\n' > "${WORK}/bin/$t"; done
  chmod +x "${WORK}/bin/"*
  export PATH="${WORK}/bin:${PATH}"
  unset NAMESPACE WORKLOAD_NAMESPACE
  cd "${WORK}" || return 1
}

run_plane() { timeout 60 bash "${ROOT}/scripts/validate-golden-path-$1.sh" "${@:2}" > "${WORK}/out" 2>&1 || true; }

@test "observability plane drives traffic to the staging workload by default" {
  run_plane observability
  # Traffic goes through the API server's service proxy (#2992), so it works for any language's image.
  grep -q "get --raw /api/v1/namespaces/staging/services/python-fawkes-path:http/proxy/health" "${WORK}/kubectl.log"
}

@test "security plane reads the python-fawkes-path Rollout in staging" {
  run_plane security
  grep -q "get rollout.argoproj.io python-fawkes-path -n staging" "${WORK}/kubectl.log"
}

@test "security plane still reads smart-alerting in fawkes" {
  run_plane security
  grep -q "get rollout.argoproj.io smart-alerting -n fawkes" "${WORK}/kubectl.log"
}

@test "resources plane reads python-fawkes-path in staging and the platform services in fawkes" {
  run_plane resources
  grep -q "get rollout.argoproj.io python-fawkes-path -n staging" "${WORK}/kubectl.log"
  grep -q "get rollout.argoproj.io dora-metrics -n fawkes" "${WORK}/kubectl.log"
  grep -q "get rollout.argoproj.io smart-alerting -n fawkes" "${WORK}/kubectl.log"
}

@test "WORKLOAD_NAMESPACE=prod moves only the workload reads" {
  export WORKLOAD_NAMESPACE=prod
  run_plane security
  grep -q "get rollout.argoproj.io python-fawkes-path -n prod" "${WORK}/kubectl.log"
  grep -q "get rollout.argoproj.io smart-alerting -n fawkes" "${WORK}/kubectl.log"
}
