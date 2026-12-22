# Plan: promotion to production needs an approver (#3053, remaining work)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3053 (Beta B3; AC-BETA-01 production half, AC-BETA-04 approver role) |
| Primary milestone | 0.5 Self-serve delivery |
| Secondary milestones | 0.4 Golden paths you can trust |
| Milestone flag | `milestone-forward`, blocked by 0.4 Golden paths you can trust |
| Track | `cluster`, access `staging` (= `fawkes-dev-aks`). Goal 1: production environment and promotion approver on AKS. |
| Planned by | Claude Code, Opus 5.5, with read access to `fawkes-dev-aks`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for task 1 (the promote step opens the prod PR) |
| ready-for-build | **no** for task 2: repository rulesets on the `-gitops` repos are owner settings |
| Sign-off | @paruff: pending |

## Objective

A merged PR on a service's `-gitops` repo, approved by a member of `uFawkes/approvers`, is the only way a new image reaches `prod`. Staging promotion stays automatic. Production deploys record DORA events.

## Cluster state on 2026-12-18 (read on `fawkes-dev-aks`)

Namespaces `staging` and `prod` exist (Pod Security `restricted`). Argo CD shows `<svc>-staging` and `<svc>-prod` Synced and Healthy for python, java, nodejs and beta-check. Earlier steps are merged (`docs/ai-sdlc/prod-environment/`: #3115, #3160, the overlay PRs).

Still open, read from `main` and GitHub: the promote step in `platform/apps/tekton/golden-path-pipeline.yaml` merges with `gh pr merge … --admin`; none of `python-`, `java-`, `nodejs-fawkes-path-gitops` has a CODEOWNERS file or a ruleset; `dora.yml` has no production-specific deployment series; the golden-path templates do not scaffold the prod path.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Promote step: staging bump merges as today but without `--admin`; the prod bump opens a PR and stops. Failing unit test over the rendered task first (built: `tests/unit/test_promote_opens_production_pr.py`) | M | Claude Code Sonnet (Cluster, staging) | — |
| 2 | Owner adds CODEOWNERS (`@uFawkes/approvers` on `overlays/prod/`) and a ruleset with no bypass actors on each `-gitops` repo; the agent drafts the files and the exact settings | S | owner | — |
| 3 | DORA: production deployment events labelled by environment; promtool cases first | M | Claude Code Sonnet | — |
| 4 | Golden-path templates scaffold both environments and the CODEOWNERS file | M | Claude Code Sonnet | 1, 2 |
| 5 | Live walk-through: a developer's prod PR is blocked, then an approver merges it | S | Claude Code Sonnet (Cluster, staging) with owner | 1, 2 |

## Acceptance criteria

1. The rendered promote task contains no `--admin` and opens, not merges, the prod PR. Test: unit test in `tests/unit/`.
2. Cluster-state check: `<svc>-staging` and `<svc>-prod` Synced and Healthy for Python and Java (pasted from Argo CD).
3. A prod PR from a `developers` member cannot merge until an `approvers` member approves (screenshots of blocked, then approved).
4. Cluster-state check: the merged PR's image digest runs in `prod` (digest from the PR and from the Pod).
5. Production deployment events reach the `dora:*` rules. Test: promtool cases; a query result pasted after the walk-through.

## Verification Strategy

Unit and promtool tests offline; criteria 2 to 5 on `fawkes-dev-aks` and GitHub, evidence on #3053.

## Factory spec block

- **Spec.** Objective, state and tasks above. Scenario: a developer's change reaches staging on its own and waits at a prod PR until an approver approves. Out of scope: a separate production cluster (Scale), GitHub Environments (#3034).
- **Acceptance criteria.** 1 to 5 above.
- **Queue entry.** Tasks 1 and 3: Project #7 "Ready for agent", label `claude-code`, P1. Task 2: "Needs human", Gate "Owner action".
- **Worker constraint.** One PR per task, each under 400 lines and at most 5 files.
- **Automated checks.** Unit tests, promtool, `kustomize build` renders, pre-commit, pr-size, commit-lint. A worker could keep `--admin` "for now" to keep runs green; criterion 1's test fails on it.
- **Merge gate.** Human reviewer (@paruff); RBAC-adjacent, so human approval; no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `platform/apps/tekton/golden-path-pipeline.yaml`, `platform/apps/prometheus/rules/dora.yml`, `templates/`, `tests/`, `docs/`. No ApplicationSet or AppProject edits without asking, no repo settings by token, no `.github/workflows/`, no agent settings.
