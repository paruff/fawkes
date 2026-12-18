# Plan: measure CI before and after the uFawkesPipe changes (#2397)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2397 (one unchecked box left) |
| Primary milestone | Continuous improvement |
| Secondary milestones | — |
| Milestone flag | none (Continuous improvement is not a release) |
| Track | `duet`. No cluster access needed: reusable workflows; workflow edits need approval (Goal 1). This last step reads run history only. |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** |
| ready-for-build | **yes** |
| Sign-off | @paruff: pending |

## Objective

Close the last box of #2397: compare median PR feedback time and runner minutes before and after the CI changes (#2451 to #2454), measured the same way as `docs/ai-sdlc/ci-optimization/baseline.md`.

## Baseline (from `baseline.md`)

Before, 30 days to 2026-11-27: 5,389 runner minutes; median push-to-last-check 3.9 min, p90 6.8 min; median 22 job names per PR push. Estimated saving: about 1,100 minutes (20%). Method: runner minutes are summed job durations without GitHub's rounding; a run's duration is first job start to last job end.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Pull 30 days of workflow runs and jobs ending 2026-12-18 from the GitHub REST API (`/actions/runs`, `/runs/{id}/jobs`), the same fields the baseline used | M | Claude Sonnet (Duet) | — |
| 2 | Compute the same four numbers; note runs or workflows added since (for example new image-bump work) that make the windows unlike | S | Claude Sonnet (Duet) | 1 |
| 3 | Add `after.md` beside `baseline.md` with both columns and the method; tick the box on #2397 with the numbers | S | Claude Haiku (Duet) | 2 |
| 4 | Owner closes #2397 or asks for follow-up | S | owner | 3 |

## Acceptance criteria

1. `docs/ai-sdlc/ci-optimization/after.md` gives runner minutes, median and p90 feedback time, and job names per push for the after window, beside the baseline. Test: reviewer checks the table against the script output pasted in the PR.
2. The method matches the baseline's, or each difference is stated. Test: reviewer check.
3. #2397's last box is ticked with the numbers. Test: the issue body.

## Verification Strategy

The PR pastes the script's raw output (run count, window, sums). The script lives in the PR description or the scratch area, not in `scripts/`, unless the owner wants it kept. Dry run; no cluster.

## Factory spec block

- **Spec.** Objective, baseline and tasks above. Scenario: the owner asks "did leaner CI save time?" and gets two numbers per metric with the same method. Out of scope: further CI changes; uFawkesPipe upstream issues.
- **Acceptance criteria.** 1 to 3 above.
- **Queue entry.** Project #7 "Ready for agent", label `claude-code`, P3.
- **Worker constraint.** One docs PR, under 400 lines.
- **Automated checks.** pre-commit, docs build, pr-size, commit-lint. A worker could pick a window that flatters the result; criterion 2 requires the same 30-day method.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `docs/ai-sdlc/ci-optimization/`. Never `.github/workflows/`, branch protection or agent settings.
