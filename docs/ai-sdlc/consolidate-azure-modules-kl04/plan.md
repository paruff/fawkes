# Plan: Consolidate Azure Terraform modules (OC-4 / KL-04)

## Current State

Two Azure Terraform configurations exist (per KL-04):

1. **`infra/azure/` (ACTIVE)** — Monolithic, live state for `fawkes-dev-aks`
   - `main.tf`: RG, VNet, subnet, AKS (system/user/spot pools), kubeconfig, RBAC
   - `backup.tf`: Recovery Services Vault, backup policies, Data Protection vault, backup staging storage
   - `dns.tf`: DNS zone, A records, public IP data source
   - `variables.tf`, `outputs.tf`, `versions.tf`, `backend.tf`

2. **`infra/terraform/modules/azure/` (TARGET)** — Modular structure
   - `resource-group/`, `vnet/`, `network/`, `database/`, `storage/`, `aks/`, `kubernetes-cluster/`
   - Example composition at `infra/terraform/examples/azure-complete-new/` (resource-group + network + kubernetes-cluster)

## Consolidation Strategy

**Make the modular structure canonical** by creating a new root module that composes the existing modules to exactly replicate the active `infra/azure/` configuration. Then migrate state.

### Module Gap Analysis

| Active `infra/azure/` resource | Modular equivalent | Gap |
|---|---|---|
| `azurerm_resource_group` | `resource-group` | ✅ Exact |
| `azurerm_virtual_network` + `azurerm_subnet` | `network` (simple) or `vnet` (complex) | Use `network` module (single subnet, matches active) |
| AKS cluster + system/user/spot pools + OIDC/workload identity/VPA/Azure RBAC/private cluster/API server access + `time_sleep` for RBAC | `kubernetes-cluster` | ❌ Needs enhancement: add `oidc_issuer_enabled`, `workload_identity_enabled`, `vertical_pod_autoscaler`, `azure_active_directory_role_based_access_control`, `private_cluster_enabled`, `api_server_access_profile`, `time_sleep` |
| Recovery Services Vault, backup policies, Data Protection vault, backup staging storage | None | ❌ New `backup` module needed |
| DNS zone, A records | None | ❌ New `dns` module needed |
| `local_file` kubeconfig | None | Can stay in root module |

## Implementation Steps

### 1. Enhance `kubernetes-cluster` module

Add missing AKS features to match `infra/azure/main.tf`:
- `oidc_issuer_enabled`, `workload_identity_enabled`
- `workload_autoscaler_profile` (VPA)
- `azure_active_directory_role_based_access_control`
- `private_cluster_enabled`
- `api_server_authorized_ip_ranges`
- `time_sleep` for RBAC propagation (or document as post-apply step)

### 2. Create `backup` module

New module at `infra/terraform/modules/azure/backup/` with:
- Recovery Services Vault
- Daily backup policy
- Data Protection backup vault + policy
- Role assignments for disk backup/snapshot
- Action group + metric alert for backup failures
- Backup staging storage account + container

### 3. Create `dns` module

New module at `infra/terraform/modules/azure/dns/` with:
- DNS zone (conditional)
- Public IP data source
- Root + wildcard A records
- DNS nameservers output

### 4. Create new root module

New root at `infra/terraform/azure/` composing:
- `module "resource_group"` → `../../modules/azure/resource-group`
- `module "network"` → `../../modules/azure/network` (simple VNet+subnet, matches active)
- `module "aks"` → `../../modules/azure/kubernetes-cluster` (enhanced)
- `module "backup"` → `../../modules/azure/backup`
- `module "dns"` → `../../modules/azure/dns`
- `local_file` for kubeconfig (stays in root)

### 5. Validate zero diff

```bash
cd infra/terraform/azure
terraform init
terraform plan -var-file=../../azure/terraform.tfvars
# Should show: Plan: 0 to add, 0 to change, 0 to destroy.
```

### 6. State migration

```bash
# In new root module directory
terraform init -migrate-state
# OR import each resource individually if needed
```

## Target Module Count Reduction

- **Before**: 2 top-level configs (`infra/azure/`, `infra/terraform/examples/azure-complete-new/`) + 7 submodules
- **After**: 1 canonical root (`infra/terraform/azure/`) + 9 submodules (added `backup`, `dns`)
- **Net**: Eliminates the duplicate monolithic config; all Azure infra defined in one place.

## Acceptance Criteria

1. `terraform plan` in new root produces **zero resource diffs** against current `fawkes-dev-aks` state
2. Module count: single canonical root module (eliminates `infra/azure/` duplication)
3. `terraform validate` + `tflint` clean on all modules

## Verification Strategy

**Red** — current state:
- `infra/azure/` and `infra/terraform/modules/azure/` diverge
- `terraform plan` in `infra/terraform/examples/azure-complete-new/` shows many adds (incomplete)

**Green** — after consolidation:
- New root `infra/terraform/azure/` with `terraform plan -var-file=../../azure/terraform.tfvars` → 0 changes
- All modules pass `terraform validate` and `tflint`
- State successfully migrated (resources managed by new root)
- Old `infra/azure/` marked deprecated or removed

## Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| State migration fails | Use `terraform state mv` for each resource; keep old state as backup |
| Module version drift | Pin `azurerm` provider version in all modules (already 5.14.0) |
| AKS recreation | Ensure `kubernetes-cluster` module matches active exactly; test plan first |
| Backup/DNS modules untested | Create modules as exact copies from `backup.tf`/`dns.tf` |
