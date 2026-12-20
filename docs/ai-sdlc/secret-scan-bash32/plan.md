# Plan: the secret validator runs on macOS bash 3.2

`scripts/check-secret-detection.sh` used `declare -A`, which needs bash 4. On macOS the system
`bash` is 3.2, so the validator exited 2 and the commit gate (`scripts/hooks/pre-commit-secret-scan.sh`)
denied every commit and failed `tests/unit/test_claude_secret_scan.py` in the pre-push run (it fails on
`main` on a Mac). CI runs Linux bash 5, which is why CI never showed it.

The per-keyword inventory counters are now plain `INV_<keyword>` variables behind two small helpers,
`inv_add` and `inv_get`. Output is unchanged. Not changed: detection patterns, exit codes, gitleaks.

## Verification Strategy

`tests/unit/test_claude_secret_scan.py::test_a_clean_add_and_commit_is_allowed_from_a_subdirectory`
failed on `main` with `declare: -A: invalid option` (run under `/bin/bash` 3.2.57) and passes with this change, all 5 cases pass.
The full pre-push unit run passes. A manual run of the validator on two files prints the same inventory
block as before.
