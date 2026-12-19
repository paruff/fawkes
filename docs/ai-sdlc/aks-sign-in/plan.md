# Plan: GitHub sign-in to Argo CD and Grafana on AKS; other UIs closed (#3052, remaining work)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3052 (Beta B1; AC-BETA-04 except the approver role) |
| Primary milestone | 0.4 Golden paths you can trust |
| Secondary milestones | — |
| Milestone flag | none (0.4 is the next release) |
| Track | `cluster`, access `staging` (= `fawkes-dev-aks`). Goal 1: sign-in to Argo CD and Grafana on AKS. |
| Planned by | Claude Code, Opus 5.5, with read access to `fawkes-dev-aks`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for tasks 1 to 3 |
| ready-for-build | **yes** for tasks 1 to 3; task 4 needs a second human's GitHub account |
| Sign-off | @paruff: pending |

## Objective

On `fawkes-dev-aks`, a `uFawkes` org member signs in with GitHub to Argo CD and Grafana over HTTPS; a signed-out visitor goes to sign-in; a GitHub user outside the org gets nothing; every other platform UI is closed. `scripts/validate-at-beta-04-sso.sh` passes on AKS.

## Cluster state on 2026-12-18 (read on `fawkes-dev-aks`)

- Argo CD Ingress `argocd.platform.ufawkes.dev`; Grafana `grafana.platform.ufawkes.dev`; webhook `hooks.platform.ufawkes.dev` (TLS, #3055). Argo CD sign-in works (Dex memory fixed).
- Still open: `space-metrics` Ingress at `space-metrics.127.0.0.1.nip.io` and `smart-alerting` Ingress at `smart-alerting.fawkes.local`, both without sign-in. `platform/apps/sonarqube-application.yaml` still commits `monitoringPasscode`. The second-user Grafana screenshot is missing.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Remove the `space-metrics` and `smart-alerting` Ingresses from the shared-cluster path; README says how to reach each (port-forward); failing guard test first | S | Claude Code Sonnet (Cluster, staging) | — |
| 2 | SonarQube `monitoringPasscode` generated per cluster (`scripts/store-secrets.sh` + ExternalSecret), removed from Git; rotate the exposed value | M | Claude Code Sonnet (Cluster, staging) | — |
| 3 | Guard test: any shared-cluster UI Ingress without TLS or outside the sign-in list fails (extend `tests/unit/test_monitoring_not_public.py`) | S | Claude Code Sonnet | — |
| 4 | Second-user check: a `developers` member signs in to both UIs; an outside account is refused (screenshots) | S | owner + a second user | 1 |
| 5 | Run `scripts/validate-at-beta-04-sso.sh` on AKS and paste it | S | Claude Code Sonnet (Cluster, staging) | 1, 2 |

## Acceptance criteria

1. Cluster-state check: `space-metrics` and `smart-alerting` have no Ingress on `fawkes-dev-aks` (pasted).
2. No committed password or passcode under `platform/`. Test: the K8s secret-scan pre-commit hook plus a unit test for the two named keys.
3. The guard test fails on a seeded UI Ingress without TLS (red pasted) and passes on `main`.
4. Screenshots on #3052: a `developers` member signed in to Grafana and Argo CD; an outside account refused.
5. Cluster-state check: `scripts/validate-at-beta-04-sso.sh` passes on AKS (pasted).

## Verification Strategy

Unit tests and the secret scan offline; criteria 1 and 5 on `fawkes-dev-aks` after Argo CD syncs; criterion 4 is human evidence.

## Factory spec block

- **Spec.** Objective, state and tasks above. Scenario: a stranger with a GitHub account finds no open Fawkes UI and cannot sign in. Out of scope: Backstage sign-in (B2, #2354, #2629), the webhook (#3055).
- **Acceptance criteria.** 1 to 5 above.
- **Queue entry.** Tasks 1 to 3: Project #7 "Ready for agent", label `claude-code`, P1. Task 4: "Needs human", Gate "Owner action".
- **Worker constraint.** One PR per task, each under 400 lines and at most 5 files.
- **Automated checks.** Unit tests, secret-scan hooks, gitleaks, pre-commit, pr-size, commit-lint. A worker could add a host to the sign-in allowlist to pass the guard; the reviewer checks every allowlist change.
- **Merge gate.** Human reviewer (@paruff) with security review; no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `platform/apps/` for the named apps, `scripts/`, `tests/`, `docs/`. No Argo CD `Application` edits without asking; never approve an Argo CD apply whose plan says "to add" for the live release; no `.github/workflows/`, no agent settings.
