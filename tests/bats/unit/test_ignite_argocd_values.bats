#!/usr/bin/env bats
# =============================================================================
# ignite.sh installs Argo CD with each cluster's own values (k3s-lan: Dex test login)
# =============================================================================

setup() {
  load ../helpers/test_helper
  setup_test_env
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/argocd.sh"
  set +u
  REPO_ROOT="$(cd "${LIB_DIR}/../.." && pwd)"
}

teardown() {
  teardown_test_env
}

@test "values: k3s-lan gets the LAN values file" {
  run argocd_extra_values_for_context k3s-lan
  assert_success
  assert_output "${REPO_ROOT}/infra/terraform/argocd/values-lan.yaml"
}

@test "values: any other context gets only the base values" {
  run argocd_extra_values_for_context minikube
  assert_success
  assert_output ""
}

@test "values: ARGOCD_EXTRA_VALUES overrides the context's files" {
  ARGOCD_EXTRA_VALUES="/a.yaml:/b.yaml" run argocd_extra_values_for_context k3s-lan
  assert_success
  assert_output "/a.yaml
/b.yaml"
}

@test "values: a missing values file stops before Terraform" {
  ARGOCD_EXTRA_VALUES="${TEST_TEMP_DIR}/nope.yaml" run argocd_extra_values_tfvar k3s-lan
  assert_failure
  assert_output --partial "nope.yaml"
}

@test "values: the Terraform variable is a JSON list of the files" {
  touch "${TEST_TEMP_DIR}/one.yaml"
  ARGOCD_EXTRA_VALUES="${TEST_TEMP_DIR}/one.yaml" run argocd_extra_values_tfvar k3s-lan
  assert_success
  assert_output "[\"${TEST_TEMP_DIR}/one.yaml\"]"
}

@test "values: no extra files is an empty list" {
  run argocd_extra_values_tfvar minikube
  assert_success
  assert_output "[]"
}
