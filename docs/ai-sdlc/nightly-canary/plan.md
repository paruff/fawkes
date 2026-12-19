# Plan: nightly verification follows a canary commit end to end (#3057)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3057 (Beta B0a; AC-BETA-03, AC-BETA-05) |
| Primary milestone | 0.5 Self-serve delivery |
| Secondary milestones | 0.4 Golden paths you can trust (Release Please gates on this run, #3043) |
| Milestone flag | `milestone-forward`, blocked by 0.4 Golden paths you can trust |
| Track | `cluster`, access `staging` (= `fawkes-dev-aks`); the same workflow must later run against `lan-cluster`. Goal 1: nightly verification follows a canary on AKS. |
| Planned by | Claude Code, Opus 5.5, with read access to `fawkes-dev-aks`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for task 1 (emitting the canary series) and task 2 |
| ready-for-build | **yes**: the owner approved this goal's workflow edits on 2026-12-12 (each PR still reviewed); both design decisions are made |
| Sign-off | @paruff: pending |

## Objective

Each nightly `golden-path-verification` run pushes one canary commit through `python-fawkes-path` (build, sign, push, gitops bump, Argo CD sync, DORA event), and the pipeline, gitops, security and dora planes each assert **that run's commit SHA**. A run that cannot follow its own SHA through is red. Canary deploys are left out of the DORA metrics.

## State on 2026-12-18

- Done: design note `design.md` (decisions: the canary is a real commit through the webhook; canaries are excluded from DORA by option A). `--expect-sha` exists in all four planes (`scripts/lib/expect-sha.sh`). #3101 makes the `dora:*` rules subtract `fawkes_canary_argocd_syncs_total` and `fawkes_canary_pipelinerun_duration_seconds_bucket`. #2953 (B0) is closed. The webhook Ingress is TLS (`hooks.platform.ufawkes.dev`, #3055).
- Not done: nothing emits the canary series; `.github/workflows/golden-path-verification.yml` does not create a canary or pass a SHA; docs and badge.
- Known gap: `dora:change_incident:by_app` can still be briefly affected by a canary sync.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Mark canary runs (commit trailer → PipelineRun label) and emit the two `fawkes_canary_*` series; failing promtool or unit test first | M | Claude Code Sonnet (Cluster, staging) | — |
| 2 | Workflow: create the empty canary commit, wait on each stage with explicit deadlines, pass the SHA to every plane; keep DORA job timestamps and `timeout-minutes` ≤ 20 (`github-actions` skill) | M | Claude Code Sonnet (Cluster, staging) | 1 |
| 3 | `docs/golden-path-verification-planes.md` and the README badge | S | Claude Code Haiku | 2 |
| 4 | Watch three scheduled runs after merge; record durations and the DORA panels | S | Claude Code Sonnet (Cluster, staging) | 2 |

## Acceptance criteria

1. Cluster-state check: a scheduled run's log shows the canary SHA and a PASS from each of the four planes against that SHA (run link).
2. A `workflow_dispatch` run given a never-built SHA goes red in the pipeline plane (run link). Test: the existing bats test for `--expect-sha` plus this run.
3. Run duration recorded in the PR, at most 20 minutes.
4. Three scheduled runs in a row green after merge, and the DORA deployment-frequency panel shows no canary inflation. Test: promtool cases from #3101 still pass; panel screenshot.

## Verification Strategy

promtool and bats locally; then the workflow runs on `[self-hosted, fawkes-lan]` against `fawkes-dev-aks`. Criteria 1, 2 and 4 are live runs; links go on #3057.

## Factory spec block

- **Spec.** Objective, state and tasks above. Scenario: someone breaks a Tekton task at 18:00; the next nightly run is red at the pipeline plane for the canary SHA instead of green on stale state. Out of scope: a second verification system; changing plane logic beyond `--expect-sha`.
- **Acceptance criteria.** 1 to 4 above.
- **Queue entry.** Project #7 "Ready for agent", label `claude-code`, P1, cluster access `staging`.
- **Worker constraint.** One PR per task, each under 400 lines and at most 5 files.
- **Automated checks.** actionlint, workflow schema check, promtool, bats, pre-commit, pr-size, commit-lint, the nightly run itself. A worker could raise `timeout-minutes` or drop a plane's `--expect-sha` to get green; criterion 3 and the reviewer's diff check stop both.
- **Merge gate.** Human reviewer (@paruff), required for workflow changes; no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `scripts/validate-golden-path-*.sh`, `tests/`, `.github/workflows/golden-path-verification.yml`, `docs/golden-path-verification-planes.md`, `platform/apps/prometheus/rules/dora.yml`. No other workflows, no Argo CD `Application`s, no agent settings, no hand changes on the cluster.
