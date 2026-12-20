# Plan: keep the cluster state clean and policed (#3223, remaining work)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3223 |
| Primary milestone | 0.4 Golden paths you can trust |
| Secondary milestones | — |
| Milestone flag | none (0.4 is the next release). **The issue has no milestone; this plan proposes 0.4** (a broken Tekton change breaks every golden path). Owner confirms. |
| Track | `cluster`, access `staging` (= `fawkes-dev-aks`). Goal 1: sync check, run pruning and PSA warn act on live cluster state. |
| Planned by | Claude Code, Opus 5.5, with read access to `fawkes-dev-aks`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for items 4 and 5 |
| ready-for-build | **yes** for 4 and 5; item 3 waits on D1 |
| Sign-off | @paruff: pending |

## Objective

A cluster whose state follows git, where a broken change shows up at sync time, old runs don't pile up, and a root pod in `fawkes` is reported and then rejected.

## Cluster state on 2026-12-18 (read on `fawkes-dev-aks`)

- Item 1 done: `platform/apps/tekton/sync-check.yaml` (#3224).
- Item 2 done and working: CronJob `tekton-prune-runs` runs hourly; its last run logged "44 runs, deleting 0", which is right: it keeps 10 finished runs per run name and the 44 are spread over six names. 20 PVCs remain in `fawkes`.
- Items 3 to 5 open: namespace `fawkes` has no Pod Security labels (`staging` and `prod` enforce `restricted`); no admission policy covers root pods in `fawkes`; Kyverno is not running (see `docs/ai-sdlc/signed-image-admission/`); no inventory script.

## Decision for the owner

**D1. Engine for the root-pod rule.** (A) A built-in ValidatingAdmissionPolicy (no new engine; Warn/Audit, then Deny). (B) A Kyverno rule, if #3058 deploys Kyverno. **Recommendation: A** now: it needs nothing new and can move to Kyverno later if #3058 lands.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Item 4: `pod-security.kubernetes.io/warn: restricted` and `audit: restricted` on `fawkes` through GitOps; render test first | S | Claude Code Sonnet (Cluster, staging) | — |
| 2 | Item 5: `scripts/cluster-inventory.sh` printing versions, nodes, PSA labels, policy engines, leftover PVCs, Argo CD app status; bats test with a stub `kubectl`; doc of its output | M | Claude Code Sonnet | — |
| 3 | Check whether any of the 20 PVCs outlives its run; if so, fix the prune selection; failing test first | S | Claude Code Sonnet (Cluster, staging) | — |
| 4 | Owner answers D1 | S | owner | — |
| 5 | Item 3: root-pod policy in Warn/Audit for `fawkes`, then Deny after a clean week | M | Claude Code Sonnet (Cluster, staging) | 4, 1 |

## Acceptance criteria

1. A Tekton change that breaks scripted TaskRuns fails the `tekton` sync (item 1; already met by #3224, link its proof).
2. Cluster-state check: `fawkes` holds at most 10 finished PipelineRuns per run name, and no workspace PVC outlives its run (pasted).
3. Cluster-state check: a server-side dry run of a root pod in `fawkes` returns a warning (after task 1), then a denial (after task 5) (pasted).
4. The inventory script runs against `fawkes-dev-aks` and its output is documented. Test: bats test plus the pasted output.

## Verification Strategy

Render tests and bats offline; criteria 2 and 3 on `fawkes-dev-aks` after Argo CD syncs; server-side dry runs leave nothing behind.

## Factory spec block

- **Spec.** Objective, state, decision and tasks above. Scenario: a change gives a Tekton step a root image; the namespace warns at once and later refuses it, before every TaskRun fails. Out of scope: other namespaces, Kyverno deployment (#3058).
- **Acceptance criteria.** 1 to 4 above.
- **Queue entry.** Tasks 1 to 3: Project #7 "Ready for agent", label `claude-code`, P2, cluster access `staging`. Task 5 after D1.
- **Worker constraint.** One PR per task, each under 400 lines and at most 5 files.
- **Automated checks.** Render tests, bats, `kustomize build`, pre-commit, pr-size, commit-lint. A worker could add an exemption to the root-pod policy for a failing Tekton image; the reviewer checks every exemption.
- **Merge gate.** Human reviewer (@paruff) with security review for task 5; no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `platform/apps/tekton/`, the namespace manifest for `fawkes`, `scripts/`, `tests/`, `docs/`. No system namespaces, no Argo CD `Application` edits without asking, no `.github/workflows/`, no agent settings.
