# Plan: align version pins on main (ADR-040)

Dependabot bumps one directory at a time, so `tests/unit/test_version_pins.py` and
`tests/unit/test_ufawkespipe_pins.py` went red on main. Follow-up to #2745.

## Approach

One version per component everywhere: Terraform aws 6.75.0, azurerm 5.15.0 and
kubernetes 3.6.0 (exact pins, provider lock blocks regenerated once per provider with
`terraform providers lock` and spliced into each lock file), uFawkesPipe v3.1.1 in the
test, docs and skeleton workflows, otel collector 0.92.0 in the tekton snippet.

## Verification Strategy

- `pytest tests/unit/test_version_pins.py tests/unit/test_ufawkespipe_pins.py` passes.
- `terraform init -lockfile=readonly` succeeds in changed directories (the pre-push
  Terraform validate hook runs it for every changed directory).
- `pytest tests/unit/` is green in CI (Python Lint & Test).
