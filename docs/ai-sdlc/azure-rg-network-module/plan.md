# Plan: the resource group and network come from the shared modules

Slice 2 of the Azure module consolidation (KL-04; slice plan in PR #3316). The owner asked on
2026-12-20 to start and speed up the consolidation, and chose to check slices against his own
plan while CI's plan still runs as the CI identity.

Change: `infra/azure` calls `infra/terraform/modules/azure/resource-group` and
`.../network` for the resource group, VNet and AKS subnet, with three `moved` blocks from the
old inline addresses. References in `backup.tf`, `dns.tf` and `outputs.tf` follow. The network
module gains `subnet_service_endpoints` (the live subnet has `Microsoft.Storage`, which the
backup staging account's network rule needs). Both modules now constrain azurerm
(`>= 5.15.0, < 6.0.0`) instead of pinning it, because the root pins 5.16.0 and two exact pins
cannot both be met (`docs/ai-sdlc/terraform-provider-constraints/plan.md`).

Open question for review: AGENTS.md section 5 says production module calls use a versioned
module, not a local path. `infra/azure` runs the dev cluster, so this slice uses a local path;
switching every call to a tagged `git::` source belongs with 0.6 "install from releases".

## Verification Strategy

- Red first: `infra/azure/tests/modules.tftest.hcl` failed with "Reference to undeclared
  module" before the change; it passes after (4 of 4 runs pass with mock providers,
  Terraform 1.15.8).
- `terraform validate` and `terraform fmt -check` pass in `infra/azure`.
- CI's Terraform Plan (PR) on this PR shows three `has moved to` lines and otherwise the same
  baseline as before (2 to add, 3 to change, 1 to destroy, all from the CI identity; none of
  them on the resource group, VNet or subnet).
- Before applying, the owner's local `terraform plan` in `infra/azure` shows the three moves
  and `No changes.` (or only drift he already knows about), and no replacement.
