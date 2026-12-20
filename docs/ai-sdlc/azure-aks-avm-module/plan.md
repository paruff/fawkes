# Plan: the AKS cluster comes from the Azure Verified Module

Slice 3 of the Azure module consolidation (KL-04, #2689; slice plan in
`docs/ai-sdlc/azure-module-consolidation/plan.md`). The owner chose the Microsoft module
spike on 2026-12-20, and the spike passed on a throwaway cluster the same day.

## What changes

`infra/azure/main.tf` stops declaring `azurerm_kubernetes_cluster.aks` and the user and Spot
`azurerm_kubernetes_cluster_node_pool`s, and calls
`Azure/avm-res-containerservice-managedcluster/azurerm` 0.11.0 instead, with the same
settings: system-assigned identity, OIDC and workload identity, Azure RBAC, Azure CNI with the
Azure network policy, VPA, manual node provisioning, authorized IP from `data.http.my_ip`.
The pools are built in `local.default_agent_pool` and `local.agent_pools` (the Spot pool
only when `spot_node_pool_max_count > 0`), so the tests can read them.

The module manages the cluster with the azapi provider, so the root adds `Azure/azapi`
2.14.0 (and the lock gains azapi and random, which the module needs) and needs Terraform
1.11 or newer. A direct `moved` block from azurerm to azapi is ambiguous, so the moves point
at the module's old azurerm addresses, and the module's own `moved` blocks carry the state on
to `azapi_resource`. Outputs read the module's outputs; `host` is built from the FQDN, as the
azurerm kubeconfig had it.

## What the spike showed (infra/terraform/spikes/aks-avm, 2026-12-20)

- Plan after the move: 7 to add, 2 to change, 0 to destroy. The cluster and user pool moved
  and were updated in place; the 7 adds are the module's own bookkeeping (kubeconfig reads,
  version and default-pool updates, name keepers, an unused random DNS prefix).
- `az aks show` before and after the apply differed only in eTags and the disabled Azure
  Policy add-on's config version (v2 to empty). The next plan said `No changes.`

## What CI's first plan showed (run 50651379672, 2026-12-20)

Against the live state, the first push planned `must be replaced` for the cluster (and so the
user pool, whose parent ID then becomes unknown). azapi 2.14.0 replaces a resource when a path in
`replace_triggers_refs` differs between state and plan; the module lists
`properties.nodeResourceGroup`, which was `MC_fawkes-dev-rg_fawkes-dev-aks_westeurope` in state
and absent from the module's body. The spike didn't hit it; the reason isn't confirmed. The fix
sets `node_resource_group` to the live name (`local.node_resource_group`), and a test pins it.

## Behaviour that differs from azurerm

- The module ignores the cluster's pool list and changes the system pool through an update
  call, so a new system VM size cannot replace the cluster; Azure refuses that change
  instead. `temporary_name_for_rotation` has no equivalent and is gone.
- `scripts/lib/terraform.sh` removes `azurerm_kubernetes_cluster_node_pool.user` from state
  before a destroy. That address no longer exists after this apply, so the helper skips the
  step; a follow-up PR points it at the module's pool address.

## Verification Strategy

- The node resource group check in `plans_against_the_live_dev_cluster` failed ("Reference to
  undeclared local value") before `local.node_resource_group` existed, then passed.
- Red first: `infra/azure/tests/node_pools.tftest.hcl` rewritten to read the module's
  locals and outputs failed with "unknown provider registry.terraform.io/hashicorp/azapi"
  before the change. After it, `terraform test` passes 8 of 8 (mock providers, Terraform
  1.15.8, module vendored locally because this sandbox can't reach the registry);
  `terraform validate` and `fmt` pass.
- CI's Terraform Plan (PR) reads the real state: it should show the two `has moved to` lines
  for the cluster and the user pool, in-place updates only, the module's bookkeeping adds,
  and otherwise the known baseline from the CI identity. Any `must be replaced` or
  `will be destroyed` on the cluster or a pool stops the PR.
- The owner's local plan shows the same before he applies by hand; after the apply, a second
  plan shows `No changes.` and `kubectl get nodes` lists the same nodes.
