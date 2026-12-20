# Plan: every Azure root, module and example on azurerm 5.16.0

Found on 2026-12-20 while CI ran the unit tests on PR #3318. `tests/unit/test_version_pins.py`
(ADR-040) fails on `main`: #3093 moved `infra/azure` to azurerm 5.16.0 while every other Azure
directory stayed on 5.15.0, and #3317 gave `resource-group` and `network` a range
(`>= 5.15.0, < 6.0.0`), which the guard reports as floating. `main` stayed green only because
the Python job is skipped when no Python or test file changes.

Change: every `hashicorp/azurerm` constraint under `infra/` is `5.16.0`, and each lock file's
azurerm block is the one Dependabot wrote for `infra/azure` (5.16.0, hashes for every platform).
This replaces the range from #3317: ADR-040 wants one exact version everywhere, and two exact
pins on the same version can both be met, so the problem the range solved
(`docs/ai-sdlc/terraform-provider-constraints/plan.md`) does not come back while they agree.

Follow-up (owner's choice, 2026-12-20): `.github/dependabot.yml`'s Azure entry now covers
`infra/azure`, every Azure module and every Azure example, with one `azurerm` group
(`group-by: dependency-name`), so the next bump lands everywhere in one PR.
`tests/unit/test_dependabot_azure_group.py` fails if a new Azure directory is left out.

## Verification Strategy

- Red first: `pytest tests/unit/test_version_pins.py -k test_versions_are_pinned_and_agree`
  fails on `main` at `5cda19a` with `tf-provider:hashicorp/azurerm: ['5.15.0', '5.16.0',
  '>= 5.15.0, < 6.0.0']`.
- After: the whole file passes (21 passed).
- `terraform init -backend=false && terraform validate` pass in `modules/azure/network`,
  `resource-group` and `kubernetes-cluster` with azurerm 5.16.0.
- CI's Terraform validate and Terratest validation jobs pass on this PR.
