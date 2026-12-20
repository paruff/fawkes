# Plan: the destroy helper finds the user pool after the AKS module move

Follow-up to slice 3 of the Azure module consolidation (KL-04, #2689, PR #3349). Before a
destroy, `tf_destroy_dir` in `scripts/lib/terraform.sh` removes the user node pool from state,
so the pool goes with the cluster and the single-instance Postgres PodDisruptionBudget can't
block a drain. It looked only for `azurerm_kubernetes_cluster_node_pool.user`. After #3349 is
applied, the pool lives at `module.aks.module.nodepools["user"].azapi_resource.this[0]`, and
the helper would silently skip the step.

Change: the helper checks both addresses (exact, fixed-string match) and removes whichever is
in state. It works before and after #3349, so the two PRs can merge in either order.

## Verification Strategy

- Red first: with a mocked `terraform state list` that lists only the module address, the
  helper ran no `state rm` before the change (0 lines). After it, it runs
  `terraform state rm module.aks.module.nodepools["user"].azapi_resource.this[0]` between the
  destroy plan and the destroy; the old azurerm address still works.
- New BATS case in `tests/bats/unit/test_ignite_azure.bats` covers the module address; CI's
  "Shell Script Tests (BATS)" runs it with the existing destroy cases (BATS is not installed in
  the sandbox where this was written).
