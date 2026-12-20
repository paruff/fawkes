# Plan: the cluster's backup resources come from a shared module

Slice 4 of the Azure module consolidation (KL-04; slice plan in PR #3316). Stacked on slice 2
(PR #3317), because the module takes the resource group and subnet from the modules that slice
adds. The owner asked on 2026-12-20 to start and speed up the consolidation.

Change: a new `infra/terraform/modules/azure/backup` holds the ten backup resources exactly as
`infra/azure/backup.tf` had them (vaults, policies, two role assignments, action group, failure
alert, staging account and container); git shows that file renamed into the module.
`infra/azure/main.tf` now calls it, with ten `moved` blocks from the old addresses; `outputs.tf` reads the module's outputs. Root variable names
don't change, so `fawkes-dev.auto.tfvars` and local tfvars keep working. The module constrains
azurerm (`>= 5.15.0, < 6.0.0`); the root pins it.

The vaults hold recovery points, so a replacement would lose them. That is why the moved blocks,
and the plan check below, matter more here than in slice 2.

## Verification Strategy

- Red first: run `backup_comes_from_its_module` in `infra/azure/tests/modules.tftest.hcl` failed
  with "Reference to undeclared module" before the change; after it, `terraform test` passes 5
  of 5 (mock providers, Terraform 1.15.8). `terraform validate` and `fmt` pass.
- CI's Terraform Plan (PR) shows ten `has moved to` lines for the backup resources, the three
  from slice 2, and otherwise the known baseline (2 add, 3 change, 1 destroy, all from the CI
  identity; the action group's change is CI's alert address, not this slice).
- The owner's local plan shows the moves and no replacement before he applies.
