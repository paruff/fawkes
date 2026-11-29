#!/usr/bin/env bats
# =============================================================================
# ignite.sh must stop on errors, never delete or deploy by surprise, and not
# print passwords
# =============================================================================

setup() {
  load ../helpers/test_helper
  setup_test_env
  export BIN="${TEST_TEMP_DIR}/bin"
  mkdir -p "${BIN}"
  export PATH="${BIN}:${PATH}"
  export LOG="${TEST_TEMP_DIR}/calls.log"
  : > "${LOG}"
}

teardown() {
  teardown_test_env
}

mock() { # mock <command> <script body>
  printf '#!/usr/bin/env bash\n%s\n' "$2" > "${BIN}/$1"
  chmod +x "${BIN}/$1"
}

mock_cluster() { # mock_cluster <context> <api server>
  mock kubectl "echo \"kubectl \$*\" >> '${LOG}'
case \"\$*\" in
  'config current-context') echo '$1' ;;
  'config view'*) echo '$2' ;;
esac"
}

@test "errexit stays on after the Argo CD cleanup check outside local" {
  mock kubectl 'exit 1'
  run bash -c 'set -euo pipefail; ENV=dev
    source "$1/common.sh"; source "$1/argocd.sh"
    maybe_cleanup_argocd_cluster_resources
    false
    echo CONTINUED' _ "${LIB_DIR}"
  assert_failure
  refute_output --partial "CONTINUED"
}

@test "cleanup: a dry run deletes nothing" {
  mock_cluster prod-cluster https://192.168.1.10:6443
  run bash "${SCRIPTS_DIR}/ignite.sh" --dry-run cleanup
  assert_success
  assert_output --partial "prod-cluster"
  run grep ' delete ' "${LOG}"
  assert_failure
}

@test "cleanup: deletes nothing unless the context name is typed" {
  mock_cluster prod-cluster https://192.168.1.10:6443
  run bash "${SCRIPTS_DIR}/ignite.sh" cleanup <<< "yes"
  assert_failure
  run grep ' delete ' "${LOG}"
  assert_failure
}

@test "cleanup: typing the context name deletes" {
  mock_cluster prod-cluster https://192.168.1.10:6443
  run bash "${SCRIPTS_DIR}/ignite.sh" cleanup <<< "prod-cluster"
  assert_success
  run grep 'delete namespace argocd' "${LOG}"
  assert_success
}

@test "apps only: refuses a cluster that does not belong to the named provider" {
  mock_cluster lan https://192.168.1.10:6443
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/cluster.sh"
  PROVIDER=azure run require_provider_cluster
  assert_failure
  assert_output --partial "192.168.1.10"
}

@test "apps only: accepts an AKS cluster for azure, and any cluster for local" {
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/cluster.sh"
  mock_cluster aks https://x.hcp.westeurope.azmk8s.io:443
  PROVIDER=azure run require_provider_cluster
  assert_success
  mock_cluster lan https://192.168.1.10:6443
  PROVIDER=local run require_provider_cluster
  assert_success
}

@test "summary: no password is printed" {
  mock kubectl 'case "$*" in *"get secret"*) echo c2VjcmV0cHc= ;; *"get ingress"*) : ;; esac'
  mock terraform 'echo name'
  mock az 'echo sub'
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/summary.sh"
  set +u
  PROVIDER=azure ENV=dev ARGO_NS=argocd ARGOCD_PASSWORD=hunter2 ROOT_DIR="${PROJECT_ROOT}"
  run print_access_summary
  assert_success
  refute_output --partial "hunter2"
  refute_output --partial "secretpw"
  assert_output --partial "get secret argocd-initial-admin-secret"
  run grep -nE 'echo .*\$\{?(ARGOCD_PASSWORD|jenkins_pwd|grafana_pwd)' "${LIB_DIR}/argocd.sh" "${LIB_DIR}/summary.sh"
  assert_failure
}

@test "aws: the Terraform directory resolves to infra/aws" {
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/providers/aws.sh"
  tf_apply_dir() { echo "apply $1"; }
  try_set_kubeconfig_from_tf_outputs() { :; }
  DRY_RUN=1 run provision_aws_cluster
  assert_success
  assert_output --regexp 'apply .*/infra/aws$'
}

@test "azure: no Terraform kubeconfig lookup, az get-credentials does that job" {
  run grep -n 'try_set_kubeconfig_from_tf_outputs' "${LIB_DIR}/providers/azure.sh"
  assert_failure
}

@test "access summary: says how to read passwords, prints none" {
  mock kubectl 'case "$*" in *"get secret"*) echo c2VjcmV0cHc= ;; esac'
  run bash "${SCRIPTS_DIR}/access-summary.sh" all
  assert_success
  refute_output --partial "secretpw"
  assert_output --partial "get secret argocd-initial-admin-secret"
  assert_output --partial "get secret grafana"
}
