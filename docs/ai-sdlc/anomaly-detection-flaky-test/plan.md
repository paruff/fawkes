# Plan: stop `test_no_anomalies_in_normal_data` flaking on main

Code Quality failed on main after #3056 merged (run 49024690326): `Python Service Coverage` reported
`anomaly-detection` as TESTS FAILED, which tripped the Main CI Health guard for every open PR. The same job had passed
on the PR run for the same change.

Cause: `test_no_anomalies_in_normal_data` draws 60 unseeded `np.random.normal` values and asserts at most 5 IQR
outliers. About 0.5% of draws give 6 (measured: 98 of 20,000; the full suite failed 1 run in 150 with
`assert 6 <= 5`; seed 345 gives 6 every time). The algorithm is not wrong. The test's input was random.

Change: draw the values from `np.random.default_rng(0)`. The assertions stay as they were.

Second cause, found while pushing: the pre-push `pytest tests/unit` hook, run from a linked worktree, exports
`GIT_DIR` and `GIT_INDEX_FILE`. `_git` in `test_terraform_apply_root_selection.py` inherited them, so its throwaway
repo's `git add -A` and `git commit` ran against the real repo and emptied its index, which then failed
`test_version_pins` (it lists files with `git ls-files`). The helper now drops every `GIT_*` variable.

Found, not fixed: `scripts/coverage-services.sh` keeps pytest's output in a variable and prints only the table row, so
CI said "TESTS FAILED" without naming the test. Printing the tail of the output for a failing service would have
saved the reproduction. Follow-up.

## Verification Strategy

- Before: seed 345 gives 6 IQR outliers (`find_seed.py` over seeds 0-4999 found it first); 1 of 150 full-suite runs
  failed with `assert 6 <= 5`.
- After: 30 of 30 full `services/anomaly-detection` runs pass (74 tests, 80% coverage).
- Root-selection tests: with `GIT_DIR`/`GIT_INDEX_FILE` set as a hook sets them, 5 failed and left 8 tracked files in
  the index before the change; 5 pass and the index keeps its 2,826 files after.
- `pytest tests/unit` passes (804) standalone and through the pre-push hook.
