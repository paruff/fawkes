# Plan: 0.7 Heads-up display, one pane of glass with value stream mapping (#3177)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3177 (AC-CP-01, AC-CP-05) |
| Primary milestone | 0.7 Heads-up display |
| Secondary milestones | 0.8 Live status (#3178 reuses the page) |
| Milestone flag | `milestone-forward`, blocked by 0.6 Install from releases; also needs #3076's ADR |
| Track | `duet`. No cluster access needed: Backstage page and docs; evidence is a non-maintainer screenshot, not cluster state (Goal 1). |
| Track escalation | **Partial mismatch, raised on #3177.** AC-CP-05 needs the VSM service running; its manifests sit in `platform/apps-deferred/vsm-service/`. Deploying it, and showing the page in the live portal, is Cluster-track work. This plan covers the Duet part and proposes a Cluster sub-issue for the deploy. |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for tasks 1 to 3 (research and the 0.7 spec) |
| ready-for-build | **no**: build tasks wait on the approved 0.7 spec, #3076's ADR and the VSM placement decision |
| Sign-off | @paruff: pending |

## Objective

Every service has one Backstage page that links to its repo, pipeline, board, image, dashboards and on-call in the tools the team already uses, and shows its value stream from work item to production with time per stage and flow metrics (lead time, cycle time, WIP, throughput). Nothing is installed in those tools and no credentials are needed for 0.7.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | For each category in `docs/ai-sdlc/release-roadmap/plan.md`'s tool table, record whether a maintained Backstage plugin or standard annotation exists (name, version, licence, last release) | M | Claude Sonnet (Duet) | — |
| 2 | Write `intent.md` and `spec.md` here: the page, the five-category minimum, VSM stages and metrics, data sources available in 0.7 (GitHub issues/PRs, Tekton, Argo CD) | M | Claude Opus (Duet) | 1 |
| 3 | Decide with the owner: VSM as a module of the DevEx service (path-to-Beta D3) or its own deployment for 0.7 | S | owner | 2 |
| 4 | Annotations and links: a catalog template change plus a doc for registering a repo Fawkes didn't create | M | Claude Sonnet (Duet) | 2, #3076 |
| 5 | VSM page in Backstage reading the VSM API (code and unit tests only) | L | Claude Sonnet (Duet) | 3 |
| 6 | Cluster sub-issue: deploy VSM and the page to AKS, non-maintainer walkthrough and screenshot | L | Claude Code Sonnet (Cluster, staging) | 4, 5 |

## Acceptance criteria

1. Spec merged, owner-approved, with the plugin table from task 1. Test: docs build plus owner approval on the PR.
2. A rendered catalog entity for a non-Fawkes repo carries links in at least five categories. Test: a unit test over the template output counts the link categories.
3. The VSM page component renders stages and the four flow metrics from a fixture. Test: a Jest test in the Backstage plugin.
4. (Cluster sub-issue) A non-maintainer registers a repo in under 10 minutes; screenshot linked on #3177.

## Verification Strategy

Duet part: docs build, the template unit test and the Jest test, all dry runs. Criterion 4 belongs to the Cluster sub-issue and is not claimed here.

## Factory spec block

- **Spec.** Objective and tasks above. Scenario: a team using Jira, Jenkins and Datadog registers its repo and sees one page linking all three, plus a value stream built from GitHub and Argo CD data. Out of scope: live status from other tools (0.8), DORA from other tools (1.0); no release waits on adopter engagement (roadmap R4).
- **Acceptance criteria.** 1 to 3 here; 4 in the Cluster sub-issue.
- **Queue entry.** Tasks 1 and 2: Project #7 "Ready for agent", label `claude-code`, P2. The rest: "Needs human", Gate "Decision" until the spec is approved.
- **Worker constraint.** One PR per task, each under 400 lines; tasks 4 and 5 may need two PRs each (`Depends on #N`).
- **Automated checks.** pre-commit, `ci-commit-lint.yml`, pr-size, artifact-chain (code PRs edit this plan's task row), Backstage plugin tests. A worker could lower the five-category threshold in the test; the reviewer checks the number against AC-CP-01.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** No `platform/` or Argo CD `Application` edits (those belong to the Cluster sub-issue, with owner approval), no catalog descriptor changes without asking, no `.github/`, no agent settings.

## Progress

- 22 Dec 2026: tasks 1 and 2 done in [`intent.md`](intent.md) and [`spec.md`](spec.md). The plugin table shows almost every plugin needs credentials, so the spec proposes links only for 0.7 (D1). Three questions for the owner are in the spec.
- 23 Dec 2026: the owner answered the spec's three questions in Slack: links only for 0.7, build the Tools card and VSM page in #3463's image, keep six VSM stages. Recorded in [`spec.md`](spec.md); the build waits for #3463.
