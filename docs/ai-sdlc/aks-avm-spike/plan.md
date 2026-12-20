# Plan: prove the AKS move to the Azure Verified Module on a throwaway cluster

Slice 3 of the Azure module consolidation (KL-04, #2689; slice plan in PR #3316). The owner
chose on 2026-12-20 to spike Microsoft's module before touching `fawkes-dev-aks`.

What I found in the module (`Azure/terraform-azurerm-avm-res-containerservice-managedcluster`,
tag v0.11.0): it manages the cluster as `azapi_resource.this` and node pools in
`modules/agentpool`, and ships `moved` blocks from `azurerm_kubernetes_cluster.this` and
`azurerm_kubernetes_cluster_node_pool.this[0]` (its UPGRADE.md: "No manual state manipulation
should be required"). So the move is `moved` blocks from our addresses to the module's old
azurerm addresses, chained by the module's own blocks. A direct statement to `azapi_resource`
is refused as ambiguous, which the mock-provider test found.

Change: `infra/terraform/spikes/aks-avm/` with `phase-a` (azurerm copy of the live cluster's
settings, one node per pool) and `phase-b` (the module, pinned to 0.11.0, azapi 2.14.0,
`enable_telemetry = false`), plus a README with the owner's steps. Nothing here touches
`infra/azure`; CI's plan workflow doesn't select `infra/terraform/spikes`.

## IPv4 check (added 2026-12-20)

The owner's first phase-a apply stopped on an IPv6 address from `curl ifconfig.me`, which the
azurerm provider rejects with a hard-to-read error. `authorized_ip_ranges` now validates IPv4
CIDRs and names `curl -4 -s ifconfig.me`; the README's example says IPv4.

## Verification Strategy

- `phase-a/tests/ipv4.tftest.hcl` accepts `203.0.113.7/32` and rejects `2001:db8::1/32`.

- `terraform validate` passes in both phases (Terraform 1.15.8; the module and its
  `avm-utl-interfaces` 0.9.0 dependency were vendored locally because the registry is blocked
  where I ran it).
- `phase-b/tests/plan.tftest.hcl` plans phase-b with mock providers: it failed with "Ambiguous
  move statements" for a direct move to `azapi_resource`, and passes with the chained moves.
- The real check is the owner's: phase-b's plan against phase-a's state (README step 3) shows
  moves and no replacement, then `No changes.` after apply. That output goes on #2689.
