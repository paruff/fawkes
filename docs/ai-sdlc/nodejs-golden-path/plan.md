# Plan: JavaScript golden path reaches staging on AKS (#2992, remaining work)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2992 (Beta 3; AC-BETA-02) |
| Primary milestone | 0.4 Golden paths you can trust |
| Secondary milestones | — |
| Milestone flag | none (0.4 is the next release) |
| Track | `cluster`, access `staging` (= `fawkes-dev-aks`). Goal 1: JavaScript golden path reaches staging on AKS. |
| Planned by | Claude Code, Opus 5.5, with read access to `fawkes-dev-aks`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **no**: the devex plane's TechDocs check needs the owner's choice (D1) |
| ready-for-build | **no**: same |
| Sign-off | @paruff: pending |

## Objective

A push to `main` in `paruff/nodejs-fawkes-path` goes through the shared pipeline to staging on AKS, the same way Python and Java do, and `golden-path-verification` passes for it on every plane.

## Cluster state on 2026-12-18 (read on `fawkes-dev-aks`)

- `nodejs-fawkes-path-staging` and `-prod` Synced and Healthy; ten recent `nodejs-fawkes-path-` PipelineRuns, all finished.
- Verification run 50074010135 (2026-12-17): success on python, java and nodejs; observability 8/8.
- Open: the devex plane, per leg 3 passed, 0 failed, 2 pending. "TechDocs Viewable" returns 403 because TechDocs forwards the plane token to the catalog and Backstage refuses a restricted token there. "Pipeline Status Viewable" has no Backstage plugin.

## Decision for the owner (options inline)

**D1. TechDocs check.** (A) Widen the plane token to a plugin-wide catalog scope (catalog write). (B) Wait for user sign-in (#2190) and check TechDocs as a signed-in user. (C) Check the docs build output instead of the Backstage page. **Recommendation: C** for Beta: it proves the docs are built without widening a token; B replaces it once sign-in lands.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Owner answers D1 on #2992 | S | owner | — |
| 2 | Devex plane TechDocs check per D1; failing bats test first | M | Claude Code Sonnet (Cluster, staging) | 1 |
| 3 | "Pipeline Status Viewable": mark not applicable with a reason, or link the Tekton dashboard; owner confirms | S | Claude Code Sonnet | 1 |
| 4 | Confirm a test asserts `paruff/nodejs-fawkes-path` matches `templates/nodejs-service/`; add it if missing | S | Claude Code Sonnet | — |
| 5 | Re-run `golden-path-verification` and post the link | S | Claude Code Sonnet (Cluster, staging) | 2, 3 |

## Acceptance criteria

1. Cluster-state check: a push to `main` starts a PipelineRun with no manual trigger and every task succeeds (PipelineRun name pasted).
2. Cluster-state check: `nodejs-fawkes-path-staging` Synced and Healthy after the gitops PR (pasted).
3. `golden-path-verification` passes for Node.js with the devex plane at 0 pending (run link).
4. A test shows the reference repo and `templates/nodejs-service/` match. Test: named in task 4.
5. `pytest tests/unit` and `scripts/render-all-applications.sh` pass.

## Verification Strategy

bats and unit tests offline; criteria 1 to 3 on `fawkes-dev-aks` through the nightly or a `workflow_dispatch` run.

## Factory spec block

- **Spec.** Objective, state, decision and tasks above. Scenario: a JavaScript team's push is in staging minutes later and the verification run says so on every plane. Out of scope: a second pipeline; Python or Java behaviour; Backstage sign-in.
- **Acceptance criteria.** 1 to 5 above.
- **Queue entry.** Task 4: Project #7 "Ready for agent", label `claude-code`, P1. Tasks 2, 3, 5: "Needs human", Gate "Decision".
- **Worker constraint.** One PR per task, each under 400 lines and at most 5 files.
- **Automated checks.** bats, unit tests, `render-all-applications.sh`, pre-commit, pr-size, commit-lint. A worker could mark the TechDocs check "skipped" to reach 0 pending; D1 decides what replaces it, and the reviewer checks.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `scripts/validate-golden-path-*.sh`, `tests/`, `docs/`. No token scope changes without D1, no Argo CD `Application` edits, no `.github/workflows/`, no agent settings.
