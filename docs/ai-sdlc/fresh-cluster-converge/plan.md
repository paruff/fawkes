# Plan: a fresh cluster converges with no hand steps (#2412)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2412 |
| Primary milestone | 0.6 Install from releases |
| Secondary milestones | 1.0 Come as you are (reproducible installs) |
| Milestone flag | `milestone-forward`, blocked by 0.5 Self-serve delivery |
| Track | `cluster`, access `local-k3d` first, then `staging`-class (a throwaway AKS). Goal 1: proof is a fresh cluster that converges (Goal 1 listed `lan-cluster,staging`; `lan-cluster` is not fresh, so this plan uses `local-k3d` and escalates that change on #2412). |
| Planned by | Claude Code, Opus 5.5, with read access to `fawkes-dev-aks`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for tasks 1 and 2 (re-baseline on a local cluster) |
| ready-for-build | **no** for the AKS run: a throwaway AKS cluster costs money and needs the owner (D1) |
| Sign-off | @paruff: pending |

## Objective

`./scripts/ignite.sh` on a fresh cluster leaves every bootstrapped Argo CD Application Synced and Healthy after one run, with no `kubectl apply` or hand edits, and every app not applied by bootstrap is either added or listed with a reason.

## State on 2026-12-18

The evidence in #2412 is from 2026-11-28 (`main` at 5ac1c17a). Much has changed since: Vault replaced by OpenBao, External Secrets wired, `staging` and `prod` added, the shared `fawkes-dev-aks` now shows every app Synced and Healthy. But that cluster was repaired over time, so it says nothing about a fresh run. The 2026-11-28 problems (CRD ordering for CloudNativePG and cert-manager with no retry, anonymous ghcr pulls, Pending OTel agents, webhook OutOfSync, `sourceNamespaces`, apps not in bootstrap) are unverified today. `ignite.sh` supports `--provider local`.

## Decision for the owner

**D1. Proof environment.** (A) `local-k3d` only, accepting that AKS-specific parts are not covered. (B) `local-k3d` first, then one throwaway AKS run from CI, destroyed after (cost: a few hours of 2 to 3 nodes). **Recommendation: B**: local finds ordering bugs cheaply; AKS is what adopters install.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Fresh `ignite.sh --provider local` run; record each Application's state after 30 minutes against the 2026-11-28 list | M | Claude Code Sonnet (Cluster, local-k3d) | — |
| 2 | One issue per remaining convergence failure, each with a failing render or sync-wave test first (`Depends on #2412`) | S | Claude Code Sonnet | 1 |
| 3 | Fixes, one PR per issue (sync waves, retry policies, `sourceNamespaces`, bootstrap list) | L | Claude Code Sonnet, or OpenCode (non-Claude) for mechanical sync-wave edits | 2 |
| 4 | Owner answers D1 | S | owner | — |
| 5 | Throwaway AKS run if D1 = B; record node count and cost; destroy | M | Claude Code Sonnet (Cluster, staging) | 3, 4 |

## Acceptance criteria

1. Cluster-state check: after one `ignite.sh` run on a fresh cluster, every bootstrapped Application is Synced and Healthy (pasted list).
2. Every Application not applied by bootstrap is added or listed with a reason in the install docs. Test: a unit test compares the bootstrap list to `platform/apps/` and fails on an unlisted app.
3. Node count after convergence is recorded with the expected cost.

## Verification Strategy

Render and unit tests offline; criterion 1 on a fresh `local-k3d` cluster (and a throwaway AKS cluster if D1 = B); never on the shared clusters.

## Factory spec block

- **Spec.** Objective, state, decision and tasks above. Scenario: an adopter runs one command on an empty cluster and half an hour later everything is green. Out of scope: the shared `fawkes-dev-aks` and `k3s-lan`; Terraform module changes.
- **Acceptance criteria.** 1 to 3 above.
- **Queue entry.** Tasks 1 and 2: Project #7 "Ready for agent", label `claude-code`, P1, cluster access `local-k3d`. Task 5: "Needs human", Gate "Decision".
- **Worker constraint.** One PR per fix, each under 400 lines and at most 5 files.
- **Automated checks.** Unit and render tests, `helm template`, pre-commit, pr-size, commit-lint; `infra/` changes need a second human reviewer. A worker could drop a failing app from bootstrap to get green; criterion 2's test requires a written reason.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `platform/bootstrap/`, `platform/apps/`, `scripts/ignite.sh` and its libs, `tests/`, `docs/`. No ArgoCD `Application` edits without asking, no `terraform apply` by hand, no `.github/workflows/`, no agent settings.
