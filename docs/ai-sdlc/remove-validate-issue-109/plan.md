# Plan: delete validate-issue-109.sh (owner decision 2026-12-21)

`scripts/validate-issue-109.sh` was a one-off check that issue 109's code-quality setup existed. It was red on `main`
(it looked for the removed detect-secrets hook, and the tfsec hook removed in PR 3389), and nothing ran it except the
`make validate-issue-109` target. The owner chose to delete it rather than update it.

## Changes

- Delete `scripts/validate-issue-109.sh` and the `validate-issue-109` make target.
- `tests/unit/test_script_safety.py` drops the script from its list of validators that must reach their summary;
  the other four stay.

## Verification Strategy

- On `main`, `bash scripts/validate-issue-109.sh` reported 1 failure (detect-secrets).
- After: `make -n validate-issue-109` reports no such target; `tests/unit/test_script_safety.py` passes (6).
- `git grep validate-issue-109` finds only `docs/archive/` and an older plan, which stay as history.
