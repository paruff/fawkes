# Plan: ignite.sh safety fixes

From the repository audit of 2026-11-28 (findings 1, 2, 9, 10, 11 and 15).

## Approach

- Keep `errexit` on outside local; handle `cleanup` after option parsing, with
  a dry run and a typed confirmation.
- Without provisioning, require the current cluster to match `--provider`.
- Print how to read passwords, never the passwords.
- Fix the AWS/GCP Terraform paths; drop the Azure lookup that always warned.

## Verification Strategy

- `bats tests/bats/unit/test_ignite_safety.bats` (kubectl mocked; nothing real
  is deleted).
- The other bats suites and `tests/unit/test_ignite_modules.sh`.

## Follow-up: regressions left after #2458

- Refuse a second argument and unknown options instead of dropping them.
- Skip the Argo CD cluster-resource cleanup in a dry run.
- `--provider local` requires a local or LAN API server and no cloud nodes, also
  after a resumed provision; the `local` environment requires `--provider local`.
