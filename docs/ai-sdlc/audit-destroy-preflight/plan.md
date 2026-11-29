# Plan: destroy fails before it changes Terraform state

Follow-up to the repository audit of 2026-11-28 (#2459 made
`backup_alert_email` required). PR: #2480.

## Approach

- `tf_destroy_dir` runs `terraform plan -destroy` before removing the AKS user
  node pool from state, so a missing or rejected variable stops the run with
  state unchanged.
- A failure during the real destroy (locks, permissions, Azure API) is out of
  scope.

## Verification Strategy

- `bats tests/bats/unit/test_ignite_azure.bats`: the plan runs before
  `state rm`, and a failing plan leaves `state rm` and `destroy` unrun.
- Terraform on a local config: `plan -destroy` fails on a missing or rejected
  variable and leaves state alone. Not run against Azure.
