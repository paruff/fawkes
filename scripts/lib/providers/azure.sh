#!/usr/bin/env bash
# =============================================================================
# Azure cloud provider provisioning
# =============================================================================
set -euo pipefail

# Source common functions
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMMON_LIB="${SCRIPT_DIR}/../common.sh"

if [[ ! -f "$COMMON_LIB" ]]; then
  echo "❌ Error: common.sh not found at $COMMON_LIB" >&2
  exit 1
fi

source "$COMMON_LIB"

# =============================================================================
# Azure-specific helper functions
# =============================================================================

# Install kubelogin for Azure AD authentication
install_kubelogin() {
  if command -v kubelogin &> /dev/null; then
    echo "✅ kubelogin already installed"
    return 0
  fi

  echo "📦 Installing kubelogin..."

  # Try to install via homebrew on macOS
  if [[ "$OSTYPE" == "darwin"* ]] && command -v brew &> /dev/null; then
    brew install Azure/kubelogin/kubelogin
    return $?
  fi

  # Install via curl for Linux
  local version="v0.1.4"
  local arch="amd64"
  local os="linux"

  if [[ "$OSTYPE" == "darwin"* ]]; then
    os="darwin"
  fi

  local url="https://github.com/Azure/kubelogin/releases/download/${version}/kubelogin-${os}-${arch}.zip"
  local tmp_dir="$(mktemp -d)"

  if ! curl -sL "${url}" -o "${tmp_dir}/kubelogin.zip"; then
    echo "❌ Failed to download kubelogin"
    rm -rf "${tmp_dir}"
    return 1
  fi

  if ! command -v unzip &> /dev/null; then
    echo "❌ unzip command not found"
    rm -rf "${tmp_dir}"
    return 1
  fi

  unzip -q "${tmp_dir}/kubelogin.zip" -d "${tmp_dir}"

  local install_dir="${HOME}/.local/bin"
  mkdir -p "${install_dir}"

  mv "${tmp_dir}/bin/${os}_${arch}/kubelogin" "${install_dir}/"
  chmod +x "${install_dir}/kubelogin"

  rm -rf "${tmp_dir}"

  echo "✅ kubelogin installed to ${install_dir}/kubelogin"
  return 0
}

# Refresh AKS cluster credentials
refresh_aks_credentials() {
  local resource_group="$1"
  local cluster_name="$2"

  if [[ -z "${resource_group}" || -z "${cluster_name}" ]]; then
    echo "❌ Error: resource_group and cluster_name are required"
    return 1
  fi

  echo "🔄 Refreshing AKS credentials for ${cluster_name} in ${resource_group}..."

  # Get cluster information (without --query for mock compatibility)
  local cluster_info
  cluster_info=$(az aks show \
    --resource-group "${resource_group}" \
    --name "${cluster_name}" \
    2> /dev/null)

  if [[ -z "${cluster_info}" ]]; then
    echo "❌ Error: Failed to get cluster information"
    return 1
  fi

  # Parse state from JSON (support both 'state' and 'provisioningState' for compatibility)
  local cluster_state
  if command -v jq &> /dev/null; then
    cluster_state=$(echo "${cluster_info}" | jq -r '.state // .provisioningState // "Unknown"')
  else
    # Fallback to grep for basic parsing if jq is not available
    cluster_state=$(echo "${cluster_info}" | grep -oP '"(state|provisioningState)"\s*:\s*"\K[^"]+' | head -1)
    cluster_state="${cluster_state:-Unknown}"
  fi

  if [[ "${cluster_state}" != "Succeeded" ]]; then
    echo "❌ Error: AKS cluster is not in 'Succeeded' state (current: ${cluster_state})"
    return 1
  fi

  # Install kubelogin if needed
  install_kubelogin

  # Get credentials
  if ! az aks get-credentials \
    --resource-group "${resource_group}" \
    --name "${cluster_name}" \
    --overwrite-existing 2> /dev/null; then
    echo "❌ Failed to get AKS credentials"
    return 1
  fi

  # Check if Azure RBAC is enabled
  local azure_rbac
  if command -v jq &> /dev/null; then
    azure_rbac=$(echo "${cluster_info}" | jq -r '.azureRbac // .aadProfile.enableAzureRbac // "false"')
  else
    azure_rbac="false"
  fi

  if [[ "${azure_rbac}" == "true" ]]; then
    echo "ℹ️  Azure RBAC is enabled, converting kubeconfig to use kubelogin..."
    kubelogin convert-kubeconfig -l azurecli 2> /dev/null || true
  fi

  echo "✅ AKS credentials refreshed successfully"
  return 0
}

# Subscription Owner does not grant blob data access, so test it before Terraform needs it.
# Writes and removes a probe blob: read access alone passes a listing, then strands the state lock.
azure_check_state_access() {
  local dir="$1" account container err
  account=$(sed -n 's/^ *storage_account_name *= *"\(.*\)"/\1/p' "$dir/backend.tf")
  container=$(sed -n 's/^ *container_name *= *"\(.*\)"/\1/p' "$dir/backend.tf")
  az account show > /dev/null 2>&1 || az login || error_exit "Azure login failed."
  local blob=(--account-name "$account" --container-name "$container" --name .ignite-access-check --auth-mode login -o none)
  if ! err=$({ az storage blob upload "${blob[@]}" --data ok --overwrite && az storage blob delete "${blob[@]}"; } 2>&1); then
    error_exit "No access to Terraform state (storage account '$account', container '$container'):
$err
If the account no longer exists, restore it (Portal > Storage accounts > Restore) before
creating a new one; see infra/azure/backend.tf.
If this is a 403, assign yourself the data role, wait a few minutes, then re-run:
  az role assignment create --role 'Storage Blob Data Contributor' \\
    --assignee \"\$(az ad signed-in-user show --query id -o tsv)\" \\
    --scope \"\$(az storage account show -n $account --query id -o tsv)\""
  fi
  echo "✅ Terraform state is accessible ($account/$container)"
}

# Run an az query; print nothing if the resource does not exist, fail on any other error.
# stderr is kept apart so az warnings never end up in the ID.
az_id_or_empty() {
  local out err_file err rc=0
  err_file=$(mktemp)
  out=$(az "$@" --query id -o tsv 2> "$err_file") || rc=$?
  err=$(< "$err_file")
  rm -f "$err_file"
  if [[ $rc -eq 0 ]]; then
    echo "$out"
  elif [[ "$err" != *NotFound* ]]; then
    echo "$err" >&2
    return 1
  fi
}

# Stop before apply if a resource the plan would create already exists. Reports only:
# importing or deleting is the operator's decision.
# shortcut: child resources (containers, policies, role assignments) are not checked, and
# top-level ones are matched by name. Add a case here if either ever misleads.
azure_check_leftovers() {
  local plan_json rg cluster exists inventory creates address type name vnet id found=""
  plan_json=$(terraform show -json "$1") || error_exit "Cannot read the Terraform plan $1"
  rg=$(jq -r '.variables.resource_group_name.value' <<< "$plan_json")
  cluster=$(jq -r '.variables.cluster_name.value' <<< "$plan_json")
  exists=$(az group exists -n "$rg") || error_exit "Cannot check resource group $rg"
  [[ "$exists" == "true" ]] || return 0
  inventory=$(az resource list -g "$rg" --query "[].[name,id]" -o tsv) \
    || error_exit "Cannot list resources in $rg"
  creates=$(jq -r '.resource_changes[]
    | select(.change.actions == ["create"] and .change.after.name != null)
    | [.address, .type, .change.after.name, .change.after.virtual_network_name // ""] | @tsv' <<< "$plan_json")
  while IFS=$'\t' read -r address type name vnet; do
    case "$type" in
      azurerm_resource_group) id=$(az_id_or_empty group show -n "$name") ;;
      azurerm_subnet) id=$(az_id_or_empty network vnet subnet show -g "$rg" --vnet-name "$vnet" -n "$name") ;;
      azurerm_kubernetes_cluster_node_pool) id=$(az_id_or_empty aks nodepool show -g "$rg" --cluster-name "$cluster" -n "$name") ;;
      *) id=$(awk -F'\t' -v n="$name" '$1 == n { print $2; exit }' <<< "$inventory") ;;
    esac || error_exit "Cannot check whether $address already exists"
    # AKS returns "resourcegroups", which terraform import rejects
    id="${id/\/resourcegroups\//\/resourceGroups\/}"
    if [[ -n "$id" ]]; then found+="  terraform import '$address' '$id'"$'\n'; fi
  done <<< "$creates"
  if [[ -n "$found" ]]; then
    error_exit "These resources already exist in Azure but not in Terraform state; apply would fail.
Nothing was changed. Either import them (in infra/azure):
$found
or, if nothing in it is needed, delete the resource group: az group delete -n $rg"
  fi
  echo "✅ No leftover resources in $rg"
}

provision_azure_cluster() {
  echo "🔧 Provider=azure selected. Applying Terraform under infra/azure..."
  local dir
  local script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  dir="${script_dir}/../../../infra/azure"
  dir="$(cd "$dir" 2> /dev/null && pwd)" || {
    echo "❌ Error: Unable to resolve Azure Terraform directory"
    return 1
  }
  azure_check_state_access "$dir"
  tf_apply_dir "$dir"
  try_set_kubeconfig_from_tf_outputs "$dir"

  # The kubeconfig Terraform just wrote is raw (kube_config_raw) - on an
  # Azure-RBAC-enabled cluster that's not directly usable, it needs
  # `kubelogin convert-kubeconfig` first (confirmed live 2026-09-16/17:
  # every apply during the westeurope migration required this by hand,
  # since this call was previously missing here even though
  # refresh_aks_credentials() already implements it correctly).
  if [[ ${DRY_RUN:-0} -eq 0 ]]; then
    local out_json resource_group cluster_name
    if out_json=$(cd "$dir" && terraform output -json 2> /dev/null); then
      resource_group=$(echo "$out_json" | jq -r 'try .resource_group_name.value // empty')
      cluster_name=$(echo "$out_json" | jq -r 'try .cluster_name.value // empty')
      if [[ -n "$resource_group" && -n "$cluster_name" ]]; then
        refresh_aks_credentials "$resource_group" "$cluster_name"
      fi
    fi
  fi

  if [[ ${DRY_RUN:-0} -eq 0 ]] && ! kubectl cluster-info &> /dev/null; then
    error_exit "Cluster not reachable after Azure Terraform apply. Ensure your Azure creds and outputs provide kubeconfig."
  fi
}

destroy_azure_cluster() {
  echo "🔧 Provider=azure selected. Destroying Terraform under infra/azure..."
  local dir
  local script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  dir="${script_dir}/../../../infra/azure"
  dir="$(cd "$dir" 2> /dev/null && pwd)" || {
    echo "❌ Error: Unable to resolve Azure Terraform directory"
    return 1
  }
  azure_check_state_access "$dir"
  tf_destroy_dir "$dir"
}
