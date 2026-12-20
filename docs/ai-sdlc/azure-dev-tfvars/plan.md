# Plan: keep the live dev cluster's Terraform values in the repo

Found on 2026-12-20, while the owner applied the fourth-node change (#3297) by hand. `infra/azure` has no tfvars in
git, and its defaults (eastus2, fawkes-rg, fawkes-aks, dns prefix fawkes, lowercase tags) don't match the live
cluster (westeurope, fawkes-dev-rg, fawkes-dev-aks, fawkes-dev). A plan from a fresh worktree showed 17 to add and
16 to destroy, a replacement of the cluster. With matching values in a temporary tfvars it showed 0 to destroy, and
the owner applied that. The owner approved drafting this on 2026-12-20.

Change: `infra/azure/fawkes-dev.auto.tfvars` with location, resource group, cluster name, DNS prefix, environment and
tags. Terraform loads `*.auto.tfvars` by itself, so a plain plan targets the live cluster. `.gitignore` ignores
`*auto.tfvars`, so it gets one named exception. No secrets: the repo is public, so `backup_alert_email` stays out and
is passed as before (`TF_VAR_backup_alert_email` locally, the `BACKUP_ALERT_EMAIL` secret in CI). README explains it.

Chosen over changing the defaults in `variables.tf`: the defaults describe a generic install for adopters, and the
auto file names one environment and can be deleted to build another.

## CI state key (added after the first CI run)

CI's `terraform-plan.yml` and `terraform-apply.yml` passed `key = azure/infra-azure.tfstate` with `-backend-config`,
while `backend.tf` and a local `terraform init` use `azure/terraform.tfstate`, the state the owner applied from (same
account `fawkestfstate01`, container `tfstate`). This PR's first CI plan read that empty state and showed
`Plan: 18 to add, 0 to change, 0 to destroy`, now under the live names. The owner chose on 2026-12-20 to fix CI here.
Both workflows now give `infra/azure` the key `azure/terraform.tfstate`; every other root keeps its key. This edits
`.github/workflows` and brings the PR to 8 files, both covered by that choice (AGENTS.md §6).

## CI never applies infra/azure (added after the second CI run)

With the right key, CI's plan (run 50622100592) read the real state: 2 to add, 3 to change, 1 to destroy. `infra/azure`
takes the API server's allowed IP (an HTTP lookup) and the cluster-admin principal (`azurerm_client_config`) from
whoever runs it, so a CI apply would swap the owner's IP for the runner's, move cluster admin to the CI identity and
change the alert address to the CI secret's. The owner chose on 2026-12-20 to stop CI applies. Now: `terraform-plan.yml`
selects `infra/azure` only on pull requests (a review plan), and `terraform-apply.yml` skips an `infra/azure` plan if
one ever arrives. `backup_alert_email` is marked sensitive, because that run printed the old address in a public log.

## Verification Strategy

- `infra/azure/tests/node_pools.tftest.hcl`, new run `plans_against_the_live_dev_cluster`: passes with the file and
  fails when it is removed (run locally with Terraform 1.15.8 and mock providers: 3 passed).
- `terraform validate` and `terraform fmt -check` pass.
- `tests/unit/test_terraform_apply_workflow.py::test_ci_reads_infra_azure_state_from_the_key_in_its_backend_tf`
  (plan and apply): red on main, green here.
- `tests/unit/test_terraform_apply_root_selection.py::test_a_push_to_main_never_plans_infra_azure_for_apply` and
  `tests/unit/test_terraform_apply_workflow.py` (`test_infra_azure_is_never_planned_for_apply_on_main`,
  `test_the_apply_loop_skips_an_infra_azure_plan_too`): red on the previous head, green here.
- This PR's CI plan still shows the runner's IP and principal as changes; that is expected for a review plan and is
  why CI never applies it. The alert address should now show as `(sensitive value)`.
- After merge, the owner runs `terraform plan` in `infra/azure` with only `TF_VAR_backup_alert_email` set: it should
  show 0 to destroy and at most the local kubeconfig file to add.
