#!/usr/bin/env bats
# =============================================================================
# #2411: Azure provisioning with ignite.sh needs no hand steps
# =============================================================================

setup() {
  load ../helpers/test_helper
  setup_test_env
  source "${LIB_DIR}/common.sh"
  source "${LIB_DIR}/prereqs.sh"
  source "${LIB_DIR}/terraform.sh"
  source "${LIB_DIR}/argocd.sh"
  source "${LIB_DIR}/providers/azure.sh"
  source "${LIB_DIR}/summary.sh"
  set +u

  export BIN="${TEST_TEMP_DIR}/bin"
  mkdir -p "${BIN}" "${TEST_TEMP_DIR}/tf"
  export PATH="${BIN}:${PATH}"
  printf '%s\n' 'terraform {' '  backend "azurerm" {' \
    '    storage_account_name = "stateacct"' \
    '    container_name       = "tfstate"' '  }' '}' > "${TEST_TEMP_DIR}/tf/backend.tf"
}

teardown() {
  teardown_test_env
}

mock() { # mock <command> <script body>
  printf '#!/usr/bin/env bash\n%s\n' "$2" > "${BIN}/$1"
  chmod +x "${BIN}/$1"
}

# A plan that creates a resource group, VNet, subnet and cluster
mock_plan() {
  cat > "${TEST_TEMP_DIR}/plan.json" << 'EOF'
{"variables":{"resource_group_name":{"value":"rg1"},"cluster_name":{"value":"aks1"}},
 "resource_changes":[
  {"address":"azurerm_resource_group.aks_rg","type":"azurerm_resource_group","change":{"actions":["create"],"after":{"name":"rg1"}}},
  {"address":"azurerm_virtual_network.aks_vnet","type":"azurerm_virtual_network","change":{"actions":["create"],"after":{"name":"aks1-vnet"}}},
  {"address":"azurerm_subnet.aks_subnet","type":"azurerm_subnet","change":{"actions":["create"],"after":{"name":"aks1-subnet","virtual_network_name":"aks1-vnet"}}},
  {"address":"azurerm_kubernetes_cluster.aks","type":"azurerm_kubernetes_cluster","change":{"actions":["create"],"after":{"name":"aks1"}}}
 ]}
EOF
  mock terraform "cat '${TEST_TEMP_DIR}/plan.json'"
}

@test "state access: passes when a probe blob can be written and removed" {
  mock az 'exit 0'
  run azure_check_state_access "${TEST_TEMP_DIR}/tf"
  assert_success
}

@test "state access: a 403 stops with the role to assign" {
  mock az 'case "$*" in *"blob upload"*) echo "AuthorizationPermissionMismatch" >&2; exit 1 ;; esac'
  run azure_check_state_access "${TEST_TEMP_DIR}/tf"
  assert_failure
  assert_output --partial "AuthorizationPermissionMismatch"
  assert_output --partial "Storage Blob Data Contributor"
  assert_output --partial "stateacct"
}

@test "leftovers: nothing reported when the resource group is absent" {
  mock_plan
  mock az 'case "$*" in "group exists"*) echo false ;; *) exit 1 ;; esac'
  run azure_check_leftovers plan.tfplan
  assert_success
}

@test "leftovers: resource group, VNet and subnet are reported, nothing is changed" {
  mock_plan
  mock az 'echo "az $*" >> "${TEST_TEMP_DIR}/az.log"
case "$*" in
  "group exists"*) echo true ;;
  "group show"*) echo /sub/rg1 ;;
  "resource list"*) printf "aks1-vnet\t/sub/rg1/vnet\nunrelated\t/sub/rg1/other\n" ;;
  "network vnet subnet show"*) echo /sub/rg1/vnet/subnet ;;
esac'
  run azure_check_leftovers plan.tfplan
  assert_failure
  assert_output --partial "terraform import 'azurerm_resource_group.aks_rg' '/sub/rg1'"
  assert_output --partial "terraform import 'azurerm_virtual_network.aks_vnet' '/sub/rg1/vnet'"
  assert_output --partial "terraform import 'azurerm_subnet.aks_subnet' '/sub/rg1/vnet/subnet'"
  refute_output --partial "azurerm_kubernetes_cluster.aks"
  refute_output --partial "unrelated"
  run grep -E 'delete|create|update' "${TEST_TEMP_DIR}/az.log"
  assert_failure
}

@test "leftovers: a failing az query stops instead of reporting clean" {
  mock_plan
  mock az 'case "$*" in "group exists"*) echo true ;; "group show"*) echo /sub/rg1 ;; "resource list"*) echo boom >&2; exit 1 ;; esac'
  run azure_check_leftovers plan.tfplan
  assert_failure
  assert_output --partial "boom"
}

@test "leftovers: a missing subnet is not an error" {
  mock_plan
  mock az 'case "$*" in
  "group exists"*) echo true ;;
  "group show"*) echo /sub/rg1 ;;
  "resource list"*) : ;;
  "network vnet subnet show"*) echo "(ResourceNotFound) gone" >&2; exit 3 ;;
esac'
  run azure_check_leftovers plan.tfplan
  assert_failure
  assert_output --partial "azurerm_resource_group.aks_rg"
  refute_output --partial "azurerm_subnet"
}

@test "leftovers: az warnings and lowercase resourcegroups do not corrupt the import ID" {
  mock_plan
  mock az 'echo "WARNING: noise" >&2
case "$*" in
  "group exists"*) echo true ;;
  "group show"*) echo /subscriptions/s/resourcegroups/rg1 ;;
  "resource list"*) : ;;
  *) echo "(ResourceNotFound) gone" >&2; exit 3 ;;
esac'
  run azure_check_leftovers plan.tfplan
  assert_failure
  assert_output --partial "'/subscriptions/s/resourceGroups/rg1'"
  refute_output --partial "WARNING: noise
/subscriptions"
}

@test "argocd workspace: AKS clusters get aks-<region>" {
  run argocd_workspace_for_server "https://fawkes-dev-abc.hcp.westeurope.azmk8s.io:443"
  assert_output "aks-westeurope"
}

@test "argocd workspace: other clusters get their own, by context (#ignite state)" {
  run argocd_workspace_for_server "https://192.168.1.10:6443" k3s-lan
  assert_output "ctx-k3s-lan"
}

@test "prereqs: tfsec and argocd are not needed to deploy" {
  for tool in kubectl terraform jq base64 openssl az; do mock "$tool" 'exit 0'; done
  PROVIDER=azure
  PATH="${BIN}" run check_prereqs
  assert_success
}

@test "prereqs: a missing deploy tool is named" {
  for tool in kubectl terraform jq base64 openssl; do mock "$tool" 'exit 0'; done
  PROVIDER=azure
  PATH="${BIN}" run check_prereqs
  assert_failure
  assert_output --partial "az"
}

@test "terraform init never upgrades the committed lock files" {
  run grep -rn -- '-upgrade' "${LIB_DIR}"
  assert_failure
}

@test "summary: Azure names come from the Terraform outputs" {
  mock terraform 'case "$*" in *resource_group_name*) echo fawkes-dev-rg ;; *cluster_name*) echo fawkes-dev-aks ;; esac'
  mock kubectl 'exit 1'
  mock az 'echo sub-id'
  PROVIDER=azure ENV=dev ARGO_NS=argocd ARGOCD_PASSWORD=x ROOT_DIR="${PROJECT_ROOT}"
  run print_access_summary
  assert_output --partial "az aks show -g fawkes-dev-rg -n fawkes-dev-aks"
}

@test "destroy: the user node pool goes with the cluster, so no PDB can block it" {
  mock terraform 'echo "terraform $*" >> "${TEST_TEMP_DIR}/tf.log"
[[ "$*" == "state list" ]] && printf "azurerm_kubernetes_cluster.aks\nazurerm_kubernetes_cluster_node_pool.user\n"
exit 0'
  mock az 'exit 0'
  PROVIDER=azure run tf_destroy_dir "${TEST_TEMP_DIR}/tf"
  assert_success
  assert_output --partial "deleted with the cluster"
  run grep -E 'state rm|destroy' "${TEST_TEMP_DIR}/tf.log"
  assert_line --index 0 "terraform plan -destroy -input=false"
  assert_line --index 1 "terraform state rm azurerm_kubernetes_cluster_node_pool.user"
  assert_line --index 2 "terraform destroy -auto-approve -input=false"
}

@test "destroy: finds the user pool at the AKS module's address too" {
  mock terraform 'echo "terraform $*" >> "${TEST_TEMP_DIR}/tf.log"
[[ "$*" == "state list" ]] && printf "%s\n" "module.aks.azapi_resource.this" "module.aks.module.nodepools[\"user\"].azapi_resource.this[0]"
exit 0'
  mock az 'exit 0'
  PROVIDER=azure run tf_destroy_dir "${TEST_TEMP_DIR}/tf"
  assert_success
  assert_output --partial "deleted with the cluster"
  run grep -E 'state rm' "${TEST_TEMP_DIR}/tf.log"
  assert_line --index 0 'terraform state rm module.aks.module.nodepools["user"].azapi_resource.this[0]'
}

@test "destroy: a variable error stops it before the state is touched" {
  mock terraform 'echo "terraform $*" >> "${TEST_TEMP_DIR}/tf.log"
case "$*" in
  "state list") echo azurerm_kubernetes_cluster_node_pool.user ;;
  *-destroy*) echo "Error: No value for required variable" >&2; exit 1 ;;
esac'
  mock az 'exit 0'
  PROVIDER=azure run tf_destroy_dir "${TEST_TEMP_DIR}/tf"
  assert_failure
  assert_output --partial "Nothing was changed"
  run grep -E 'state rm|terraform destroy' "${TEST_TEMP_DIR}/tf.log"
  assert_failure
}

@test "destroy: a dry run leaves the state alone" {
  mock terraform 'echo "terraform $*" >> "${TEST_TEMP_DIR}/tf.log"'
  mock az 'exit 0'
  DRY_RUN=1 run tf_destroy_dir "${TEST_TEMP_DIR}/tf"
  assert_success
  run grep 'state rm' "${TEST_TEMP_DIR}/tf.log"
  assert_failure
}

@test "state access: read-only access is not enough, writing must work" {
  mock az 'case "$*" in *"blob upload"*) echo "AuthorizationPermissionMismatch" >&2; exit 1 ;; esac'
  run azure_check_state_access "${TEST_TEMP_DIR}/tf"
  assert_failure
  assert_output --partial "Storage Blob Data Contributor"
}

@test "destroy: finds the pool even when Terraform is still writing after the match" {
  # grep -q on a pipe would exit early, SIGPIPE terraform and fail the pipeline
  mock terraform 'echo "terraform $*" >> "${TEST_TEMP_DIR}/tf.log"
if [[ "$*" == "state list" ]]; then
  echo azurerm_kubernetes_cluster_node_pool.user
  sleep 0.3
  echo azurerm_virtual_network.aks_vnet
fi'
  mock az 'exit 0'
  set -o pipefail
  PROVIDER=azure run tf_destroy_dir "${TEST_TEMP_DIR}/tf"
  assert_success
  run grep 'state rm' "${TEST_TEMP_DIR}/tf.log"
  assert_success
}
