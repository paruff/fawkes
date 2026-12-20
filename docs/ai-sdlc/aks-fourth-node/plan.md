# Plan: keep three user nodes so fawkes-dev-aks can lose one

`KubeCPUOvercommit` reported on 2026-12-20 (01:48Z) that pod CPU requests exceed what fawkes-dev-aks can hold after
losing a node by 3.04 CPU. Request cuts (#3295, and the smart-alerting, Loki and Tempo round) free about 2.1 CPU.
The owner chose to add a node as well on 2026-12-20.

The cluster runs one system node and a user pool autoscaled between 1 and 3 `Standard_D4ads_v6` nodes, with 2
running. The autoscaler adds nodes for pending pods, not for spare capacity, so it never reaches 3 on its own.

Change: the default `user_node_pool_min_count` goes from 1 to 3 (max stays 3, within the 24-vCPU quota the README
sizes for, with room for one upgrade surge node). That is one more 4-vCPU VM running all the time.

## Order of operations

`infra/` changes need a second human reviewer (AGENTS.md §8). If `infra/azure` is applied from a local
`terraform.tfvars`, set `user_node_pool_min_count = 3` there too, because a tfvars value overrides the default.

## Verification Strategy

- `infra/azure/tests/node_pools.tftest.hcl`: new assertion that the user pool's `min_count` is 3 (fails on main,
  where it is 1). Run in CI by `terraform-tests.yml`.
- The PR's `terraform plan` shows only an in-place update of `azurerm_kubernetes_cluster_node_pool.user`
  (`min_count` 1 -> 3).
- After apply: `kubectl get nodes` lists three `aks-user-` nodes, and `KubeCPUOvercommit` resolves in the alert channel.
