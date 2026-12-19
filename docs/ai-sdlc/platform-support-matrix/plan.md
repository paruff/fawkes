# Plan: support the most popular Git hosts, registries and clouds (#2976)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2976 |
| Primary milestone | 0.8 Live status |
| Secondary milestones | 1.0 Come as you are, 1.x More tools and clouds |
| Milestone flag | `milestone-forward`, blocked by 0.7 Heads-up display; depends on #3076 (deployment config) |
| Track | `duet`. No cluster access needed: post-Beta scoping and planning (Goal 1). Later verification runs per combination are Cluster work, each its own issue. |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **no**: the owner confirms the order (D1) and the token model (D2) |
| ready-for-build | **no**: same, and #3076's ADR first |
| Sign-off | @paruff: pending |

## Objective

A support matrix (Git host × registry × cloud) that lists only combinations verified by a linked CI run, one install runbook per cloud behind a "choose your platform" page, and no long-lived personal tokens in any supported path.

## Decisions for the owner (options inline)

- **D1. Order.** Proposed: Git hosts GitLab, then Bitbucket; registries ACR, ECR, GAR, then Docker Hub; clouds EKS (`infra/aws` exists), then GKE (new module). The owner sets the order alone; no release waits on adopter or advisory-board input (roadmap R4).
- **D2. Token model.** (A) One GitHub App per Git host for job and source access (#2600 for GitHub), workload identity or OIDC for ACR, ECR and GAR, a scoped robot or deploy token where none exists (ghcr, GitLab, Docker Hub). (B) Keep fine-grained PATs, scoped per repo. **Recommendation: A**; it removes classic `repo` PATs, which is criterion 3.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Owner answers D1 and D2 on #2976 | S | owner | — |
| 2 | `docs/` support-matrix page: rows for every combination, "verified" only with a run link; today's only row is GitHub + ghcr + AKS | S | Claude Sonnet (Duet) | 1 |
| 3 | Inventory of host-specific code: Tekton trigger, gitops PR step, Backstage scaffolder and catalog, DORA collector, `build-and-push`, signing | M | Claude Sonnet (Duet) | — |
| 4 | Spec per first combination (GitLab + ghcr + AKS): what changes, using #3076's config keys and #3079 | M | Claude Opus (Duet) | 1, 3, #3076 |
| 5 | One `goal` issue per combination in the order of D1, each with its Cluster verification step | S | Claude Haiku (Duet) | 4 |

## Acceptance criteria

1. The support-matrix page exists and marks a combination supported only with a linked CI run. Test: a unit test parses the page table and fails on a "verified" row without a run URL.
2. The host-specific inventory lists every file a second Git host or registry touches. Test: reviewer check against `git grep -i github` over `platform/` and `templates/`.
3. Each combination in D1 has a `goal` issue naming its runbook and its Cluster verification run. Test: issue links from this plan.

## Verification Strategy

The matrix unit test, docs build, and the inventory reviewed against a grep. Dry run; no cluster.

## Factory spec block

- **Spec.** Objective, decisions and tasks above. Scenario: a GitLab + AWS team opens the matrix page and sees what is verified and what is not. Out of scope: anything blocking #1805; self-hosted GitLab and on-prem registries until a customer asks.
- **Acceptance criteria.** 1 to 3 above.
- **Queue entry.** Task 3: Project #7 "Ready for agent", label `claude-code`, P3. The rest: "Needs human", Gate "Decision".
- **Worker constraint.** One PR per task, each under 400 lines.
- **Automated checks.** pre-commit, docs build, the matrix unit test, pr-size, commit-lint. A worker could mark a row verified without a run; the matrix test fails it.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `docs/`, `tests/unit/` and new issues. No `platform/`, `infra/`, `templates/`, `.github/` or agent settings in this plan.
