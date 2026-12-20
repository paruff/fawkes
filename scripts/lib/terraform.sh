#!/usr/bin/env bash
# =============================================================================
# File: scripts/lib/terraform.sh

set -euo pipefail
# Purpose: Terraform operations - apply, destroy, output handling
# =============================================================================

tf_apply_dir() {
  local dir="$1"
  if [[ ! -d "$dir" ]]; then
    error_exit "Terraform directory not found: $dir"
  fi
  echo "🚀 Running Terraform in $dir"
  pushd "$dir" > /dev/null

  # Ensure Azure subscription and tenant env vars are set from az CLI context if available
  if command -v az > /dev/null 2>&1; then
    if ! az account show > /dev/null 2>&1; then
      echo "[ERROR] Azure CLI is not logged in"
      echo "[ACTION] Running: az login"
      if ! az login; then
        error_exit "Azure login failed. Please authenticate and try again."
      fi
    fi
    export ARM_SUBSCRIPTION_ID="${ARM_SUBSCRIPTION_ID:-$(az account show --query id -o tsv 2> /dev/null || true)}"
    export ARM_TENANT_ID="${ARM_TENANT_ID:-$(az account show --query tenantId -o tsv 2> /dev/null || true)}"
    echo "✅ Using Azure subscription: ${ARM_SUBSCRIPTION_ID}"
  fi

  terraform init -lockfile=readonly -input=false 2>&1 | tee terraform.log

  terraform plan -input=false -out=plan.tfplan 2>&1 | tee -a terraform.log
  if [[ "${PROVIDER:-}" == "azure" ]]; then
    azure_check_leftovers plan.tfplan
  fi

  local rc=0
  if [[ ${DRY_RUN:-0} -eq 1 ]]; then
    echo "[DRY-RUN] Skipping terraform apply in $dir"
  else
    terraform apply -input=false plan.tfplan 2>&1 | tee -a terraform.log
    rc=${PIPESTATUS[0]}
  fi
  popd > /dev/null

  if [[ $rc -ne 0 ]]; then
    error_exit "Terraform apply failed for $dir; see $dir/terraform.log"
  fi
}

tf_destroy_dir() {
  local dir="$1"
  if [[ ! -d "$dir" ]]; then
    error_exit "Terraform directory not found: $dir"
  fi
  echo "🗑️  Destroying Terraform in $dir"
  pushd "$dir" > /dev/null
  if command -v az > /dev/null 2>&1; then
    export ARM_SUBSCRIPTION_ID="${ARM_SUBSCRIPTION_ID:-$(az account show --query id -o tsv 2> /dev/null || true)}"
    export ARM_TENANT_ID="${ARM_TENANT_ID:-$(az account show --query tenantId -o tsv 2> /dev/null || true)}"
  fi
  terraform init -lockfile=readonly -input=false 2>&1 | tee terraform.log
  local rc=0
  if [[ ${DRY_RUN:-0} -eq 1 ]]; then
    echo "[DRY-RUN] Skipping terraform destroy in $dir"
  else
    # Deleting the node pool on its own drains it, and a PodDisruptionBudget (the
    # single-instance Postgres) blocks that. Deleting the cluster removes it without a drain.
    # The pool's address before and after infra/azure moved onto the AKS module (#2689).
    local pool=""
    local candidate
    local in_state=""
    # Read the whole list first: "| grep -q" stops early and pipefail then reports no match.
    if [[ "${PROVIDER:-}" == "azure" ]]; then
      in_state=$(terraform state list) || error_exit "Cannot list the Terraform state in $dir"
    fi
    for candidate in "azurerm_kubernetes_cluster_node_pool.user" \
      'module.aks.module.nodepools["user"].azapi_resource.this[0]'; do
      if grep -qxF "$candidate" <<< "$in_state"; then
        pool="$candidate"
        break
      fi
    done
    if [[ -n "$pool" ]]; then
      # A bad or missing variable must fail here, not after the pool has left the state.
      terraform plan -destroy -input=false 2>&1 | tee -a terraform.log \
        || error_exit "Terraform cannot plan the destroy of $dir; see $dir/terraform.log. Nothing was changed."
      echo "ℹ️  The user node pool is deleted with the cluster; removing it from state first"
      terraform state rm "$pool" 2>&1 | tee -a terraform.log
    fi
    terraform destroy -auto-approve -input=false 2>&1 | tee -a terraform.log
    rc=${PIPESTATUS[0]}
  fi
  popd > /dev/null
  if [[ $rc -ne 0 ]]; then
    error_exit "Terraform destroy failed for $dir; see $dir/terraform.log"
  fi
}

try_set_kubeconfig_from_tf_outputs() {
  local dir="$1"
  local out_json
  pushd "$dir" > /dev/null
  if ! out_json=$(terraform output -json 2> /dev/null); then
    popd > /dev/null
    echo "[WARN] No Terraform outputs available in $dir; leaving KUBECONFIG unchanged." >&2
    return 0
  fi
  popd > /dev/null
  # Try kubeconfig_path first
  local path
  path=$(echo "$out_json" | jq -r 'try .kubeconfig_path.value // empty')
  if [[ -n "$path" && -f "$path" ]]; then
    export KUBECONFIG="$path"
    export TF_VAR_kubeconfig_path="$path"
    echo "✅ Using kubeconfig path from Terraform output: $path"
    return 0
  fi
  # Try kubeconfig content
  local content
  content=$(echo "$out_json" | jq -r 'try .kubeconfig.value // empty')
  if [[ -n "$content" ]]; then
    local tmpkc
    tmpkc=$(mktemp -t fawkes-kubeconfig-XXXX.yaml)
    printf "%s" "$content" > "$tmpkc"
    export KUBECONFIG="$tmpkc"
    export TF_VAR_kubeconfig_path="$tmpkc"
    echo "✅ Wrote kubeconfig from Terraform output to: $tmpkc"
    return 0
  fi
  echo "[WARN] Terraform outputs in $dir do not include kubeconfig_path or kubeconfig; leaving KUBECONFIG unchanged." >&2
}
