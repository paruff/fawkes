# Plan: close out the golden-path ApplicationSet redesign (#2120)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2120 |
| Primary milestone | 0.5 Self-serve delivery |
| Secondary milestones | 0.4 Golden paths you can trust (AC-BETA-02 runs on these Applications) |
| Milestone flag | `milestone-forward`, blocked by 0.4 Golden paths you can trust |
| Track | `duet`. No cluster access needed: ApplicationSet redesign, rendered with helm and kustomize (Goal 1). |
| Track escalation | **Mismatch, raised on #2120.** The design is already built; what is left is proof that the generated Applications are live in their own namespaces, which is cluster state. The Cluster planner read it on 2026-12-18 (below). This plan therefore only closes the issue with evidence; no Duet build work remains. |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes**: one evidence-and-close task |
| ready-for-build | **yes**: nothing to build |
| Sign-off | @paruff: pending |

## Objective

Show that every acceptance criterion of #2120 is met on `main`, post the evidence, and recommend the owner close the issue.

## State on 2026-12-18 (read from `main` and from Argo CD on `fawkes-dev-aks`)

| #2120 criterion | Where it is met |
|---|---|
| `golden-paths` ApplicationSet separate from platform infra | `platform/bootstrap/golden-paths-applicationset.yaml` (#2543) |
| python-fawkes-path generated alpha/beta/prod without regression | Matrix of service × environment, now `staging` and `prod` (#3115, #3160); `python-fawkes-path-staging` and `-prod` Synced and Healthy |
| Each environment in its own namespace, not `fawkes` | Namespaces `staging` and `prod`, Pod Security `restricted` (#3115) |
| A new language needs no ApplicationSet edit | Node.js was added by `platform/apps/golden-paths/nodejs-fawkes-path/` alone (#3200); the ApplicationSet file was not touched |
| Dedicated AppProject | `project-golden-paths-staging.yaml`, `project-golden-paths-prod.yaml` |

Difference from the issue text: the tiers are `staging` and `prod` (owner decision, 2026-12-15), not alpha/beta/prod, and the namespaces are shared per environment (`staging`, `prod`), not `fawkes-<language>-<environment>`. Both are owner decisions recorded in `docs/ai-sdlc/prod-environment/`.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Post the table above on #2120 with links to the PRs and files, and the two differences | S | Claude Haiku (Duet) | — |
| 2 | Owner confirms the differences are acceptable and closes #2120, or names what is missing | S | owner | 1 |
| 3 | The old `golden-paths` AppProject (`project-golden-paths.yaml`): confirm nothing uses it and open a removal issue (removal: #3258) | S | Claude Sonnet (Duet) | 1 |

## Acceptance criteria

1. #2120 carries a comment mapping each criterion to a file or PR on `main`. Test: every link in the comment resolves.
2. The owner has closed #2120 or listed what is missing. Test: the issue state.
3. A removal issue exists for the old AppProject, or a note says why it stays. Test: link on #2120.

## Verification Strategy

Links resolve; no render is needed because nothing changes. The live-state evidence above came from the Cluster planner's read on 2026-12-18; it is not re-run by a Duet worker.

## Factory spec block

- **Spec.** Objective, state and tasks above. Scenario: a maintainer reads #2120 and sees each criterion met with a link. Out of scope: any change to ApplicationSets or AppProjects.
- **Acceptance criteria.** 1 to 3 above.
- **Queue entry.** Project #7 "Ready for agent", label `claude-code`, P3.
- **Worker constraint.** Comments and one new issue; no PR.
- **Automated checks.** None apply (no PR). The reviewer checks the links.
- **Merge gate.** Human reviewer (@paruff) closes the issue; the worker never closes it.
- **Out-of-scope guard.** No edits to `platform/bootstrap/`, Argo CD `Application`s or ApplicationSets.
