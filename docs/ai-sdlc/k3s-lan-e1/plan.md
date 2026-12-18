# Plan: k3s-lan is a usable dev-test cluster that passes the E1 suite (#2903)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2903 (handoff: #3154; gate scope: #3150) |
| Primary milestone | Continuous improvement |
| Secondary milestones | 0.4 Golden paths you can trust (the LAN release gate runs before Release Please) |
| Milestone flag | none (Continuous improvement is not a release) |
| Track | `cluster`, access `lan-cluster` (context `k3s-lan`). Goal 1: k3s-lan must pass the E1 suite. |
| Planned by | Claude Code, Opus 5.5, with read access to `k3s-lan`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for task 2 (the Node.js image tag on LAN) |
| ready-for-build | **no**: 9 person-supplied secrets (owner) and the #3150 gate-scope decision |
| Sign-off | @paruff: pending |

## Objective

`k3s-lan` passes the same E1 acceptance suite as `fawkes-dev-aks`, apart from documented AKS-only checks, and `make test-live-lan` and the Release Gate (LAN k3s) workflow are green. Exit is also allowed as "blocked on a named human action".

## Cluster state on 2026-12-18 (read on `k3s-lan`)

- Nodes `lima-k3s-server`, `colima-lan`, `paruff-ser` Ready; 25 Argo CD apps.
- Not Healthy: `openbao-secrets` (9 person-supplied ExternalSecrets have no value, #3154), `python-fawkes-path` and `nodejs-fawkes-path` (Degraded). The Node.js pods run `ghcr.io/paruff/nodejs-fawkes-path:v0.1.0`, a placeholder tag that was never published, so they are in ImagePullBackOff. Two analysis pods in `fawkes` are in Error.

## Decision for the owner

**D1 (#3150). Which apps the gate requires.** (A) Every Argo CD app, as now; the owner supplies all 9 secrets. (B) A required list (platform core plus the golden paths) in one file read by `scripts/check-lan-cluster.sh` and `tests/smoke/test_argocd.py`; optional apps are reported, not failed. **Recommendation: B**: a dev-test cluster should not go red because an optional integration lacks a personal token.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Owner answers D1 on #3150 and stores the secrets the required list needs with `scripts/put-secret.sh` | S | owner | — |
| 2 | Node.js on LAN: find why the LAN Application runs the placeholder tag (path or overlay difference from AKS) and fix it through GitOps | M | Claude Code Sonnet (Cluster, lan-cluster) | — |
| 3 | `python-fawkes-path` Degraded on LAN: find the unhealthy resource and fix it through GitOps | M | Claude Code Sonnet (Cluster, lan-cluster) | — |
| 4 | Required-app list per D1 in one file, used by both checks; failing test first | M | Claude Code Sonnet | 1 |
| 5 | Run `make check-lan-cluster`, `make test-live-lan`, then the workflow; record AKS-only exceptions in the docs | S | Claude Code Sonnet (Cluster, lan-cluster) | 2 to 4 |

Use an isolated kubeconfig (`kubectl config view --minify --flatten --context k3s-lan`) for repo scripts; take an OpenBao backup before any node reboot.

## Acceptance criteria

1. Cluster-state check: every required app is Synced and Healthy on `k3s-lan` (pasted from Argo CD).
2. `make test-live-lan` passes (pasted).
3. The Release Gate (LAN k3s) workflow is green (run link).
4. AKS-only checks are listed with reasons in the E1 docs. Test: docs build plus reviewer check.
5. If blocked: #2903 names the exact human action and what it unblocks.

## Verification Strategy

Unit test for the required-app list offline; criteria 1 to 3 on `k3s-lan` through GitOps only; nothing applied by hand.

## Factory spec block

- **Spec.** Objective, state, decision and tasks above. Scenario: a contributor runs `make test-live-lan` on the LAN cluster and gets green, or a list of exactly what a person must supply. Out of scope: new nodes, storage moves (NFS needs asking), AKS.
- **Acceptance criteria.** 1 to 5 above.
- **Queue entry.** Tasks 2 and 3: Project #7 "Ready for agent", label `claude-code`, P1, cluster access `lan-cluster`. Task 1: "Needs human", Gate "Owner action".
- **Worker constraint.** One PR per task, each under 400 lines and at most 5 files.
- **Automated checks.** Smoke tests, `check-lan-cluster.sh`, pre-commit, pr-size, commit-lint. A worker could move a failing app to "optional" to get green; the required list is owner-approved and the reviewer checks every change to it.
- **Merge gate.** Human reviewer (@paruff); no self-merge; never auto-merge.
- **Out-of-scope guard.** No secret values in Git or transcripts; never delete Secret `openbao/openbao-unseal-key` or OpenBao's volume; no Argo CD `Application` edits without asking; no `.github/workflows/`; no agent settings.
