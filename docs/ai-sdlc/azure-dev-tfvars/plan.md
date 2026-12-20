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

## Verification Strategy

- `infra/azure/tests/node_pools.tftest.hcl`, new run `plans_against_the_live_dev_cluster`: passes with the file and
  fails when it is removed (run locally with Terraform 1.15.8 and mock providers: 3 passed).
- `terraform validate` and `terraform fmt -check` pass.
- `tests/unit/test_terraform_apply_workflow.py::test_ci_reads_infra_azure_state_from_the_key_in_its_backend_tf`
  (plan and apply): red on main, green here.
- This PR's next CI plan should read the real state and show 0 to destroy and at most the local kubeconfig to add.
  If the CI identity lacks read access to fawkes-dev-rg, the plan fails instead, which is safe.
- After merge, the owner runs `terraform plan` in `infra/azure` with only `TF_VAR_backup_alert_email` set: it should
  show 0 to destroy and at most the local kubeconfig file to add.
