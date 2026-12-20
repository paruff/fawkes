#!/usr/bin/env bats
# =============================================================================
# ignite.sh keeps Argo CD's Terraform state per cluster, and adopts a release it finds
# =============================================================================

setup() {
  load ../helpers/test_helper
  setup_test_env
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/argocd.sh"
  set +u
  export BIN="${TEST_TEMP_DIR}/bin" CALLS="${TEST_TEMP_DIR}/calls"
  mkdir -p "${BIN}"
  : > "${CALLS}"
  export PATH="${BIN}:${PATH}"
  ARGO_NS=argocd
}

teardown() {
  teardown_test_env
}

mock() { # mock <command> <script body>; every call is logged to $CALLS
  printf '#!/usr/bin/env bash\necho "%s $*" >> "%s"\n%s\n' "$1" "${CALLS}" "$2" > "${BIN}/$1"
  chmod +x "${BIN}/$1"
}

@test "workspace: AKS keeps aks-<region>, whatever the context" {
  run argocd_workspace_for_server "https://fawkes-dev-abc.hcp.westeurope.azmk8s.io:443" fawkes-dev-aks
  assert_output "aks-westeurope"
}

@test "workspace: each other cluster gets its own, named after its context" {
  run argocd_workspace_for_server "https://192.168.1.10:6443" k3s-lan
  assert_output "ctx-k3s-lan"
  run argocd_workspace_for_server "https://127.0.0.1:6443" minikube
  assert_output "ctx-minikube"
}

@test "workspace: a context name is made safe for Terraform" {
  run argocd_workspace_for_server "https://127.0.0.1:6443" "kind-Fawkes Test/1"
  assert_output "ctx-kind-fawkes-test-1"
}

@test "workspace: no context falls back to default, as before" {
  run argocd_workspace_for_server "https://192.168.1.10:6443" ""
  assert_output "default"
}

@test "adopt: an empty workspace imports the release already on the cluster" {
  mock terraform 'exit 0'
  mock kubectl 'echo "sh.helm.release.v1.argocd.v3"'
  run argocd_adopt_existing_release
  assert_success
  run cat "${CALLS}"
  assert_output --partial "terraform import -input=false helm_release.argocd argocd/argocd"
}

@test "adopt: a workspace that already has state is left alone" {
  mock terraform '[[ "$1 $2" == "state list" ]] && echo helm_release.argocd; exit 0'
  mock kubectl 'echo "sh.helm.release.v1.argocd.v3"'
  run argocd_adopt_existing_release
  assert_success
  run cat "${CALLS}"
  refute_output --partial "terraform import"
}

@test "adopt: a cluster without the release imports nothing" {
  mock terraform 'exit 0'
  mock kubectl 'exit 0'
  run argocd_adopt_existing_release
  assert_success
  run cat "${CALLS}"
  refute_output --partial "terraform import"
}

@test "adopt: a failed import stops before any plan or apply" {
  mock terraform '[[ "$1" == import ]] && exit 1; exit 0'
  mock kubectl 'echo "sh.helm.release.v1.argocd.v3"'
  run argocd_adopt_existing_release
  assert_failure
  assert_output --partial "Nothing was applied"
}

@test "adopt: a kubectl error stops instead of guessing there is no release" {
  mock terraform 'exit 0'
  mock kubectl 'echo "Unable to connect" >&2; exit 1'
  run argocd_adopt_existing_release
  assert_failure
  run cat "${CALLS}"
  refute_output --partial "terraform import"
}
