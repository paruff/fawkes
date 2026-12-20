# Plan: scaffolding a Python service also onboards it (#2599)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2599 (AC-BETA-01) |
| Primary milestone | 0.5 Self-serve delivery |
| Secondary milestones | — |
| Milestone flag | `milestone-forward`, blocked by 0.4 Golden paths you can trust |
| Track | `duet`. No cluster access needed: template and script work (Goal 1). |
| Track escalation | **Partial mismatch, raised on #2599.** The last criterion ("a fresh scaffold reaches staging") is a live run on AKS. This plan covers the template work; task 6 is a Cluster sub-issue for the proof. |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for tasks 2 and 3 (template steps and their tests) |
| ready-for-build | **no**: the gitops-repo token access (D1) and the image visibility step (#2601) are open; the template is a catalog entity, so the owner approves its change |
| Sign-off | @paruff: pending |

## Objective

A service scaffolded from `templates/python-service/` reaches staging with no maintainer action. Today four steps are manual: create `<name>-fawkes-path-gitops`, open the PR adding `platform/apps/golden-paths/<name>-fawkes-path/config.yaml`, give the pipeline token access to the new gitops repo, and make the ghcr package public (#2601).

## State on 2026-12-18

`templates/python-service/template.yaml` runs `fetch:template`, `publish:github`, `github:webhook`, `catalog:register`. It creates no gitops repo and opens no config PR. The manual runbook is `docs/runbooks/scaffold-a-service-by-hand.md`.

## Decision for the owner

**D1. How the pipeline gets write access to a new gitops repo.** (A) The fine-grained token `tekton-gitops-github-token` covers all repos of the owner, so new repos are included. (B) A GitHub App installed on all repos (#2600). (C) The owner adds each repo by hand (today). **Recommendation: B**, because it removes a long-lived personal token (also #2976); A is the stopgap if #2600 is far off.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Owner answers D1 and approves the template change | S | owner | — |
| 2 | Failing test, then a second `publish:github` step creating `<name>-fawkes-path-gitops` from a skeleton under `templates/python-service/` (copy of `python-fawkes-path-gitops` structure) | M | Claude Sonnet (Duet) | — |
| 3 | Failing test, then a `publish:github:pull-request` step opening the `golden-paths` config PR against `paruff/fawkes`; a person still merges it | M | Claude Sonnet (Duet) | 2 |
| 4 | Token access per D1 (config or docs only; no secret values in Git) | S | Claude Sonnet (Duet) | 1 |
| 5 | Update the runbook: which steps are now automatic | S | Claude Haiku (Duet) | 3 |
| 6 | Cluster sub-issue: a fresh scaffold reaches staging; link PipelineRun and Argo CD sync | M | Claude Code Sonnet (Cluster, staging) | 3, 4, #2601 |

## Acceptance criteria

1. The template's steps include a gitops-repo `publish:github` and a `publish:github:pull-request` for the config file. Test: a unit test in `tests/unit/` parses `template.yaml` and asserts both steps and their inputs.
2. The gitops skeleton renders. Test: `kustomize build` (offline render) of its `overlays/beta` and `overlays/prod` succeeds in a unit test.
3. The config file the PR adds matches the shape of the existing `platform/apps/golden-paths/*/config.yaml`. Test: schema check in the same unit test.
4. (Task 6) A fresh scaffold reaches staging with no maintainer action; links on #2599.

## Verification Strategy

Criteria 1 to 3: unit tests and offline renders, dry run. Criterion 4 belongs to the Cluster sub-issue and is not claimed here.

Task 2 (2026-12-19, owner approved the template change in Slack): after `publish`, the template
fetches `templates/python-service/gitops-skeleton` into `./gitops` and publishes it as the public
`<repo>-gitops` (Argo CD has no repository credentials). The skeleton is a trimmed copy of
`python-fawkes-path-gitops`: base (Rollout, Services, ServiceAccount, ServiceMonitor, the two
AnalysisTemplates) and `overlays/beta` and `overlays/prod`, the two the ApplicationSet deploys. Left out:
the dev-only root and chaos files, `overlays/alpha`, the Ingress and the AWS IRSA annotation. Test:
`tests/unit/test_python_template_creates_gitops_repo.py`, red before (5 failed), green after; it renders
both overlays with `kubectl kustomize`.

Task 3 (2026-12-19): after the gitops repo, the template renders
`templates/python-service/golden-path-config/config.yaml` and opens a `publish:github:pull-request`
against `paruff/fawkes` adding `platform/apps/golden-paths/<repo>/config.yaml`, with no merge input.
Test: `tests/unit/test_python_template_opens_golden_path_pr.py`, red before (4 failed), green after;
adding an `autoMerge` input fails it. Not verified: that Backstage's GitHub token may open PRs on the
platform repo (the Cluster sub-issue, task 6).

Task 5 (2026-12-20): `docs/runbooks/scaffold-a-service-by-hand.md` now says steps 2 and 3 are done
by the template (a person still merges the onboarding PR) and keeps the by-hand route for services
scaffolded earlier. Steps 1 and 4 stay manual until sign-in (#2190) and task 4 (D1). Docs only;
`mkdocs build --strict` passes.

## Factory spec block

- **Spec.** Objective, state, decision and tasks above. Scenario: a developer fills the Backstage form and the only human step left is a reviewer merging the config PR. Out of scope: sign-in (#2190), Java and Node.js templates (same pattern later).
- **Acceptance criteria.** 1 to 3 here; 4 in the Cluster sub-issue.
- **Queue entry.** Tasks 2 and 3: Project #7 "Ready for agent", label `claude-code`, P1, once the owner approves the template change. Task 1: "Needs human", Gate "Decision".
- **Worker constraint.** One PR per task, each under 400 lines.
- **Automated checks.** pre-commit, unit tests, artifact-chain (each code PR edits its row here), pr-size, commit-lint. A worker could make the config PR auto-merge; criterion 3's test asserts it does not, and the merge gate catches it.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `templates/python-service/`, `tests/unit/`, `docs/runbooks/`. No `platform/`, Argo CD `Application`s, `.github/`, secrets or agent settings.
