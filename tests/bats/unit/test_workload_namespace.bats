#!/usr/bin/env bats
# The golden-path workload runs in staging and prod, not in fawkes (#3053). The planes that check the
# python-fawkes-path Rollout take WORKLOAD_NAMESPACE (default staging); platform planes keep NAMESPACE.

bats_require_minimum_version 1.5.0

setup() {
  ROOT="$(cd "${BATS_TEST_DIRNAME}/../../.." && pwd)"
  export WORK="${BATS_TEST_TMPDIR}" REPORT_DIR="${BATS_TEST_TMPDIR}/reports"
  mkdir -p "${WORK}/bin"
  # kubectl records its arguments and answers with an empty object.
  printf '#!/usr/bin/env bash\necho "$*" >> "$WORK/kubectl.log"\necho "{}"\n' > "${WORK}/bin/kubectl"
  chmod +x "${WORK}/bin/kubectl"
  export PATH="${WORK}/bin:${PATH}"
  unset NAMESPACE WORKLOAD_NAMESPACE APP_NAME
}

@test "gitops plane checks the staging workload by default" {
  # shellcheck disable=SC1091
  source "${ROOT}/scripts/validate-golden-path-gitops.sh"
  [ "$NAMESPACE" = "staging" ]
}

@test "progressive-delivery plane reads the Rollout in staging by default" {
  run bash "${ROOT}/scripts/validate-golden-path-progressive-delivery.sh"
  grep -q "get rollout python-fawkes-path -n staging" "${WORK}/kubectl.log"
}

@test "WORKLOAD_NAMESPACE=prod points both planes at prod" {
  export WORKLOAD_NAMESPACE=prod
  # shellcheck disable=SC1091
  source "${ROOT}/scripts/validate-golden-path-gitops.sh"
  [ "$NAMESPACE" = "prod" ]
  run bash "${ROOT}/scripts/validate-golden-path-progressive-delivery.sh"
  grep -q "get rollout python-fawkes-path -n prod" "${WORK}/kubectl.log"
}

@test "gitops plane reads the per-environment Application, not the old one in fawkes" {
  # shellcheck disable=SC1091
  source "${ROOT}/scripts/validate-golden-path-gitops.sh"
  check_application_status > /dev/null 2>&1 || true
  grep -q "application python-fawkes-path-staging " "${WORK}/kubectl.log"
}
