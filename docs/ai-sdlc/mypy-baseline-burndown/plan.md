# Plan: MyPy Baseline Burndown (Issue #2227)

## Objective

Burn down the mypy baseline (212 errors across 18 directories) by fixing type errors one directory per PR.

## Background

The `.mypy-baseline` file currently lists 18 directories with pre-existing type errors that are skipped by the mypy pre-commit hook. This technical debt needs to be resolved incrementally.

## Strategy

Fix directories in order of increasing complexity (fewest errors first), one directory per PR. Each fix:
1. Runs mypy on the target directory
2. Fixes all reported type errors
3. Removes the directory from `.mypy-baseline`
4. Verifies with pre-commit hooks and unit tests

## Directories to Fix (in order)

| Priority | Directory | Errors |
|----------|-----------|--------|
| 1 | services/feedback-bot | 1 |
| 2 | services/dora-metrics | 3 |
| 3 | services/nps | 2 |
| 4 | extensions/data-platform | 3 |
| 5 | services/discovery-metrics | 16 |
| 6 | services/anomaly-detection | 7 |
| 7 | services/insights | 6 |
| 8 | services/friction-cli | 3 |
| 9 | services/feedback-cli | 3 |
| 10 | services/vsm | 11 |
| 11 | extensions/ai | 11 |
| 12 | services/experimentation | 42 |
| 13 | services/ai-code-review | 12 |
| 14 | services/analytics-dashboard | 16 |
| 15 | services/feedback | 17 |
| 16 | services/smart-alerting | 24 |
| 17 | services/devex-survey-automation | 42 |
| 18 | services/space-metrics | 42 |

## Verification Strategy

For each directory fix:
1. **Type Check**: Run `python -m mypy --ignore-missing-imports --explicit-package-bases <directory>` — must pass with 0 errors
2. **Pre-commit**: Run `pre-commit run --all-files` — all hooks must pass (ruff, black, commit-lint, mypy, etc.)
3. **Unit Tests**: Run `pytest <directory>/tests/` — all existing tests must pass
4. **PR Size**: Changes limited to ~400 lines per PR (one directory)
5. **CI Gate**: Code Quality workflow must pass on PR

## Current Progress (Part 1 - PR #2819)

- ✅ 14 directories fixed (153 errors)
- ✅ Removed from `.mypy-baseline`
- ✅ All pre-commit hooks pass
- ✅ Unit tests pass

## Remaining Work (Part 2)

- services/smart-alerting (24 errors) — WIP
- services/devex-survey-automation (42 errors)
- services/space-metrics (42 errors)

## Acceptance Criteria

- [ ] All 18 directories removed from `.mypy-baseline`
- [ ] `mypy --ignore-missing-imports --explicit-package-bases services/` passes cleanly
- [ ] Pre-commit hooks pass on all changes
- [ ] No regression in existing test suites
- [ ] Each PR targets a single directory
- [ ] Each PR has its own Verification Strategy section in this plan
