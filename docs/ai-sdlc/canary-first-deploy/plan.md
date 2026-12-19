# Plan: prove the canary fix on a first deploy (#3204, remaining work)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3204 (part of AC-BETA-02, #2992) |
| Primary milestone | 0.4 Golden paths you can trust |
| Secondary milestones | — |
| Milestone flag | none (0.4 is the next release). **The issue has no milestone; this plan proposes 0.4.** Owner confirms. |
| Track | `cluster`, access `staging` (= `fawkes-dev-aks`). Goal 1: canary analysis runs against live Rollouts and Prometheus. |
| Planned by | Claude Code, Opus 5.5, with read access to `fawkes-dev-aks`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **no**: the owner chooses how to stage two deliberate failures on a shared environment (D1) |
| ready-for-build | **no**: same |
| Sign-off | @paruff: pending |

## Objective

Show live that the merged fix (option 3: `initialDelay 90s`, `consecutiveErrorLimit 4`, `failureLimit 0`) does both jobs: a first deploy with no Ready stable pods completes without a manual retry, and a canary returning 5xx still aborts on the first measurement.

## State on 2026-12-18

Merged and live: #3212 plus the four gitops PRs (nodejs #6, java #5, python #28, beta-check #3). All eight `*-canary-success` AnalysisTemplates carry the new values; `tests/unit/test_canary_analysis_template.py` was red first and passes. Two acceptance criteria remain, both live proofs.

## Decision for the owner

**D1. Where to stage the two failures.** (A) `beta-check-fawkes-path`, which exists for checks like this: one gitops PR pins a non-existent stable tag (first-deploy case), a second deploys an image that returns 5xx (abort case), a third reverts. All through GitOps, in `staging` only. (B) A throwaway new service scaffolded for the test. (C) Accept the unit test as enough and close. **Recommendation: A**: no new service, no hand changes, and `staging` only.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Owner answers D1 | S | owner | — |
| 2 | A 5xx-returning test image (env flag in the beta-check app, not a new image if possible) | M | Claude Code Sonnet | 1 |
| 3 | GitOps PR: first-deploy case on beta-check `staging`; record Rollout and AnalysisRun status | S | Claude Code Sonnet (Cluster, staging) | 1 |
| 4 | GitOps PR: 5xx case; record the failed AnalysisRun | S | Claude Code Sonnet (Cluster, staging) | 2, 3 |
| 5 | Revert PR; confirm beta-check is Synced and Healthy again | S | Claude Code Sonnet (Cluster, staging) | 4 |

## Acceptance criteria

1. Cluster-state check: the first-deploy Rollout completes with no manual `retry` (Rollout and AnalysisRun status pasted on #3204).
2. Cluster-state check: the 5xx canary aborts at the first measurement (failed AnalysisRun pasted).
3. Cluster-state check: after the revert, `beta-check-fawkes-path-staging` is Synced and Healthy.
4. `tests/unit/test_canary_analysis_template.py` still passes.

## Verification Strategy

Unit test offline; criteria 1 to 3 on `fawkes-dev-aks` through gitops PRs on the beta-check repo only.

## Factory spec block

- **Spec.** Objective, state, decision and tasks above. Scenario: a team's very first deploy rolls out without anyone pressing retry, while a bad canary still stops at once. Out of scope: changing the AnalysisTemplate values; `prod`; services other than beta-check.
- **Acceptance criteria.** 1 to 4 above.
- **Queue entry.** Project #7 "Needs human", Gate "Decision"; then "Ready for agent", label `claude-code`, P1, cluster access `staging`.
- **Worker constraint.** One PR per task, each under 400 lines.
- **Automated checks.** Unit tests, `kustomize build` of the gitops repo, pre-commit, pr-size, commit-lint. A worker could loosen `failureLimit` to get the first case through; the unit test fails on any value but 0.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** Only the beta-check gitops repo and its app; never `prod`, never hand changes or `kubectl argo rollouts` commands on the cluster, no `.github/workflows/`, no agent settings.
