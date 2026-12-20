# Plan: consolidate the Azure Terraform into modules, one small PR at a time

Replaces closed PR #2688 (owner's choice, 2026-12-20). Closes KNOWN_LIMITATIONS KL-04 at the
end. Takes in #2689 (AKS on the Azure Verified Module). Milestone: 0.9 "infrastructure the
GitOps way" (proposed). Facts checked against `main` on 2026-12-20.

## Where it stands

`infra/azure` is the only root that runs the live cluster (westeurope, `fawkes-dev-rg`,
`fawkes-dev-aks`). Every resource sits inline in it: resource group, VNet and subnet, AKS cluster,
user and spot pools, cluster-admin role assignment, backup (Recovery Services and Data Protection
vaults, policies, alert, staging storage) and DNS (zone, two A records). No root calls
`infra/terraform/modules/azure/*`; only `infra/terraform/examples/azure-complete-new` does.

The owner applies `infra/azure` by hand. CI plans it on pull requests against the real state
(`azure/terraform.tfstate`) and never applies it (#3306). That CI plan is not clean today: it
shows 2 to add, 3 to change, 1 to destroy, all from who runs it (runner IP in the API server's
allowed ranges, the CI identity as cluster admin, the CI alert address, `upgrade_settings`, a
local kubeconfig file). The same plan shows on azurerm 5.15.0 and 5.16.0 (#3093).

## Rules for every slice

- `infra/azure` stays the live root. Resources move into modules **inside** it with `moved`
  blocks, so state moves in the same apply that changes the code. No `terraform state mv` by hand,
  no second root, no new backend key.
- A slice's PR shows its own plan from the owner's machine in the PR body: `0 to destroy` and no
  `must be replaced`. CI's plan must differ from the baseline above by nothing but the slice.
- Each PR stays under 400 lines and under two days of agent work.
- The owner applies each slice by hand before the next one opens.

## Slices

| # | Slice | Done when |
| --- | --- | --- |
| 0 | Merge #3093 (azurerm 5.16.0) and apply it | Owner's plan shows no changes |
| 1 | Make CI's plan match the owner's: pass allowed IP ranges and the admin principal as variables (tfvars), not from who runs it | CI plan on `infra/azure` shows no changes |
| 2 | Resource group and network into `modules/azure/resource-group` and `modules/azure/network` | `moved` blocks only, no changes |
| 3 | AKS cluster and node pools (#2689) | See below |
| 4 | Backup resources into a `backup` module | `moved` blocks only, no changes |
| 5 | DNS zone and records into a `dns` module | `moved` blocks only, no changes |
| 6 | Delete the unused modules (`aks`, `vnet`, the old `kubernetes-cluster` if replaced), update KL-04 | Nothing references them; examples still validate |

Slice 1 is what makes slices 2 to 6 safe to review from CI, and it is also the first step
toward CI-gated apply in 0.9.

## Slice 3 and the Azure Verified Module (#2689)

# 2689 asks for `Azure/avm-res-containerservice-managedcluster`. Its README (read 2026-12-20)

requires the **azapi** provider (`~> 2.12`) and creates the cluster as `azapi_resource`, not
`azurerm_kubernetes_cluster`. So slice 3 changes the cluster's resource type and provider in
state, which a plain `moved` block between modules does not cover. Two ways, to be proven on a
throwaway cluster first, never on `fawkes-dev-aks`:

- a. `removed` (keep the cloud resource) for the azurerm cluster and pools, plus `import`
  blocks into the AVM module's `azapi_resource` addresses, in one apply;
- b. keep our own `kubernetes-cluster` module on azurerm with `moved` blocks, and leave AVM as a
  later, separate decision.

Slice 3 starts with a spike that answers: does the AVM module's plan after (a) show zero changes
for the live cluster's settings (OIDC, workload identity, Azure RBAC, overlay networking, VPA,
authorized IP ranges, pools)? If not, take (b). #2689's estimate of about nine days does not fit
one slice, so its work splits again once the spike is done.

## Verification Strategy

- Baseline: CI's Terraform Plan (PR) on #3093 (run job 156234179709) shows
  `Plan: 2 to add, 3 to change, 1 to destroy`, all from the runner's context.
- After slice 1: CI's plan on `infra/azure` shows `No changes.`
- After each of slices 2, 4, 5: the PR's CI plan shows only `has moved to` lines and
  `No changes.`; the owner's local plan shows the same before apply.
- Slice 3: the spike's plan output on a throwaway cluster, linked from #2689, before any PR
  against `fawkes-dev-aks`.
- After slice 6: `terraform validate` passes for `infra/azure` and every example; KL-04 is
  marked resolved with links to the slice PRs.
- `infra/azure/tests/*.tftest.hcl` keep passing in every slice.
