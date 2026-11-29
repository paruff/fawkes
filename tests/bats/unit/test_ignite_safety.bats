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

@test "apps only: accepts an AKS cluster for azure, and a LAN cluster for local" {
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

@test "a second command is refused, not dropped" {
  mock_cluster prod-cluster https://192.168.1.10:6443
  mock terraform 'exit 1'
  run bash "${SCRIPTS_DIR}/ignite.sh" dev cleanup < /dev/null
  assert_failure
  assert_output --partial "Unexpected argument 'cleanup'"
  run cat "${LOG}"
  assert_output ""
}

@test "dry run: leaves Argo CD cluster resources alone, even with AUTO_CLEAN_ARGO" {
  mock kubectl "echo \"kubectl \$*\" >> '${LOG}'
case \"\$*\" in 'get crd -o name') echo crd/applications.argoproj.io ;; esac"
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/argocd.sh"
  ENV=local DRY_RUN=1 AUTO_CLEAN_ARGO=1 run maybe_cleanup_argocd_cluster_resources
  assert_success
  run grep ' delete ' "${LOG}"
  assert_failure
}

@test "apps only: local refuses cloud and public clusters" {
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/cluster.sh"
  for target in \
    "aks https://x.hcp.westeurope.azmk8s.io:443" \
    "eks https://x.gr7.us-east-1.eks.amazonaws.com" \
    "gke_p_z_c https://10.0.0.2" \
    "renamed https://34.90.1.2" \
    "custom https://10.example.com:6443"; do
    mock_cluster ${target}
    PROVIDER=local run require_provider_cluster
    assert_failure
  done
}

@test "apps only: local accepts loopback, private and LAN clusters" {
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/cluster.sh"
  for server in https://127.0.0.1:61681 https://localhost:6443 'https://[::1]:6443' \
    https://kubernetes.docker.internal:6443 https://192.168.1.12:6443 https://10.1.2.3 \
    https://172.20.0.2:6443 https://100.100.1.1:6443 https://mmm4:6443 https://box.local:6443; do
    mock_cluster lan "${server}"
    PROVIDER=local run require_provider_cluster
    assert_success
  done
}

@test "the local environment refuses a cloud provider" {
  mock_cluster aks https://x.hcp.westeurope.azmk8s.io:443
  mock terraform 'exit 1'
  run bash "${SCRIPTS_DIR}/ignite.sh" --dry-run --provider azure --only-apps local < /dev/null
  assert_failure
  assert_output --partial "needs --provider local"
}

@test "an unknown option is refused, so a mistyped --dry-run is not a real run" {
  mock terraform 'exit 1'
  mock_cluster lan https://192.168.1.10:6443
  run bash "${SCRIPTS_DIR}/ignite.sh" --dryrun local < /dev/null
  assert_failure
  assert_output --partial "Unknown option '--dryrun'"
  run cat "${LOG}"
  assert_output ""
}

@test "resume: local re-checks the cluster when provisioning is skipped" {
  # A copy, so the state file is not the repository's.
  cp -R "${SCRIPTS_DIR}" "${TEST_TEMP_DIR}/scripts"
  echo '{"runs":{"local:local:aks::":{"steps":{"provision_cluster":{"status":"done"}}}}}' \
    > "${TEST_TEMP_DIR}/.ignite-state.json"
  mock terraform 'exit 1'
  mock_cluster aks https://x.hcp.westeurope.azmk8s.io:443
  run bash "${TEST_TEMP_DIR}/scripts/ignite.sh" --resume --cluster-name aks local < /dev/null
  assert_failure
  assert_output --partial "is not a local cluster"
}

@test "local: userinfo and numeric hosts are refused, k3d's 0.0.0.0 is accepted" {
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/cluster.sh"
  for server in https://10.0.0.1:x@evil.example https://u:p@34.1.2.3 \
    https://134744072 https://0x08080808 https://10.1; do
    run is_local_server "${server}"
    assert_failure
  done
  run is_local_server https://0.0.0.0:6550
  assert_success
}

@test "local: a cloud cluster behind a local address is refused by its nodes" {
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/cluster.sh"
  for id in azure:///subscriptions/x aws:///eu-west-1a/i-1 gce://p/z/n; do
    mock kubectl "case \"\$*\" in
  'config current-context') echo tunnel ;;
  'config view'*) echo https://127.0.0.1:6443 ;;
  'get nodes'*) echo '${id}' ;;
esac"
    PROVIDER=local run require_provider_cluster
    assert_failure
  done
  # Node list unreadable: refuse rather than guess.
  mock kubectl "case \"\$*\" in
  'config current-context') echo tunnel ;;
  'config view'*) echo https://127.0.0.1:6443 ;;
  'get nodes'*) exit 1 ;;
esac"
  PROVIDER=local run require_provider_cluster
  assert_failure
}
