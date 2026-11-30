# Plan: AKS node pool sizes and a Spot pool

Traces to the Beta cluster work (paruff/fawkes#2353). The dev cluster is
rebuilt, so the new sizes take effect at the next rebuild; nothing is migrated.

Needs first: the quota in [`infra/azure/README.md`](../../../infra/azure/README.md#quota-these-sizes-need),
and the same values in the local `terraform.tfvars`, which overrides the defaults.

## Verification Strategy

- `terraform test` in `infra/azure` (`tests/node_pools.tftest.hcl`): sizes, the
  opt-in Spot pool, its taint and label, and subnet room for every node.
- `terraform plan` on empty state with the example values: three pools as intended.
- After a rebuild on AKS: every node is `Ready` and allows 50 pods; a pod with
  the Spot toleration and node selector brings a Spot node up from zero, and the
  node is removed after the pod goes.
