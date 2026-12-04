# Plan: AT-E1 harness defaults and AT-E1-012 fixes

Traces to the acceptance goal paruff/fawkes#2636 (children #2635, #2631). The
harness reported platform failures that were really wrong defaults: cluster and
resource-group names, ArgoCD namespace, a node minimum the dev cluster cannot
meet, stale ServiceMonitor names, and bash 4-only syntax on macOS bash 3.2.

## Verification Strategy

- Red first: `make validate-at-e1-001`, `-006` and `-012` on `fawkes-dev-aks`
  fail with the old defaults (cluster not found, 0 ServiceMonitors, bad
  substitution).
- Green: the same targets with default arguments pass 001 and 006; 012 runs
  with no bash errors and fails only on genuine platform gaps (002, 003, 005, 009).
- `shellcheck` and `shfmt` via pre-commit on every changed script.
- No test removed; the node minimum is a Makefile variable derived from
  `infra/azure/terraform.tfvars` (1 system + 1 user node).
