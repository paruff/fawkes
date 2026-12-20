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

## Found along the way (not changed)

CI's `terraform-plan.yml` and `terraform-apply.yml` pass `key = azure/infra-azure.tfstate` with `-backend-config`,
while `backend.tf` and a local `terraform init` use `azure/terraform.tfstate`, the state the owner applied against.
If CI ever plans `infra/azure`, it plans against a different state blob and would create a second cluster. This file
makes that plan target the right names, but the state key still differs; that needs its own change (workflows, ask
first per AGENTS.md §6).

## Verification Strategy

- `infra/azure/tests/node_pools.tftest.hcl`, new run `plans_against_the_live_dev_cluster`: passes with the file and
  fails when it is removed (run locally with Terraform 1.15.8 and mock providers: 3 passed).
- `terraform validate` and `terraform fmt -check` pass.
- After merge, the owner runs `terraform plan` in `infra/azure` with only `TF_VAR_backup_alert_email` set: it should
  show 0 to destroy and at most the local kubeconfig file to add.
