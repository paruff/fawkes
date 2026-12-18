# Plan: the cluster rejects an unsigned image (#3058)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #3058 (Beta B6a; AC-BETA-06) |
| Primary milestone | 0.4 Golden paths you can trust |
| Secondary milestones | 1.0 Come as you are (signed distribution) |
| Milestone flag | none (0.4 is the next release) |
| Track | `cluster`, access `staging` (= `fawkes-dev-aks`). Goal 1: proves the cluster rejects an unsigned image. |
| Planned by | Claude Code, Opus 5.5, with read access to `fawkes-dev-aks`: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **yes** for tasks 2 and 3 (design note, failing Kyverno CLI test; no cluster needed) |
| ready-for-build | **no**: no admission engine that can verify signatures runs on AKS (D1) |
| Sign-off | @paruff: pending |

## Objective

In the golden-path namespaces `staging` and `prod`, admission rejects a Pod whose image is not signed by the golden-path pipeline's key or keyless identity, and the nightly verification proves the rejection. Target mode is Enforce (owner, 2026-12-12), after an Audit phase with no violations from legitimate Python, Java and JavaScript images.

## Cluster state on 2026-12-18 (read on `fawkes-dev-aks`)

- **No Kyverno.** No `kyverno` namespace, no `ClusterPolicy` CRD, no Argo CD Application for it, although `platform/apps/kyverno/` and `platform/policies/` exist in the repo. Draft PR #3250 edits Kyverno generate policies but does not deploy Kyverno.
- Only built-in ValidatingAdmissionPolicies run (six AKS-managed, plus `github-listener-pipelineruns`). Those cannot verify signatures.
- `staging` and `prod` enforce Pod Security `restricted`.

## Decision for the owner

**D1. Which engine verifies signatures.** (A) Deploy Kyverno from `platform/apps/kyverno/` and use a `verifyImages` ClusterPolicy (matches the issue, the existing `tests/kyverno/` and `platform/policies/`). (B) Sigstore policy-controller, narrower and lighter. **Recommendation: A**: the repo already carries Kyverno policies and tests, and #3250 shows it is wanted. Deploying it needs a new Argo CD Application, which needs owner approval.

## Tasks

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Owner answers D1 and approves deploying the engine | S | owner | — |
| 2 | Design note here: key or keyless identity, namespaces (`staging`, `prod`; never `kube-system`, `argocd`, `kyverno`, `tekton-*`, `openbao`), Audit-to-Enforce criteria | S | Claude Code Opus | — |
| 3 | Failing Kyverno CLI test in `tests/kyverno/`: unsigned image denied, signed golden-path image admitted | M | Claude Code Sonnet | 2 |
| 4 | Deploy the engine through GitOps (Application, approved in task 1), resource limits and labels | M | Claude Code Sonnet (Cluster, staging) | 1 |
| 5 | The policy in Audit | S | Claude Code Sonnet (Cluster, staging) | 3, 4 |
| 6 | `scripts/validate-golden-path-admission.sh` (picked up by the workflow's glob) plus a bats test; server-side dry run, nothing left behind | M | Claude Code Sonnet (Cluster, staging) | 5 |
| 7 | Switch to Enforce once the policy report is clean | S | Claude Code Sonnet (Cluster, staging) | 6 |

## Acceptance criteria

1. `kyverno test tests/kyverno/` passes (output pasted).
2. Cluster-state check: the engine's pods are Ready on `fawkes-dev-aks` and its Argo CD Application is Synced and Healthy.
3. Cluster-state check: the policy report shows no violations from golden-path images while in Audit (pasted).
4. After Enforce, a server-side dry run of an unsigned image in `staging` is denied with the policy name in the message (pasted).
5. The nightly run shows the admission check PASS, and Python, Java and Node.js deploys still succeed (links).

## Verification Strategy

Kyverno CLI tests and bats offline; criteria 2 to 5 on `fawkes-dev-aks` through GitOps only, evidence on #3058.

## Factory spec block

- **Spec.** Objective, state, decision and tasks above. Scenario: someone pushes an image built outside the pipeline to `staging`; admission refuses it and names the policy. Out of scope: system namespaces, signing changes in the pipeline.
- **Acceptance criteria.** 1 to 5 above.
- **Queue entry.** Tasks 2 and 3: Project #7 "Ready for agent", label `claude-code`, P1. Tasks 4 to 7: "Needs human", Gate "Decision" until D1.
- **Worker constraint.** One PR per task, each under 400 lines and at most 5 files.
- **Automated checks.** Kyverno CLI tests, bats, `helm lint`/`helm template` for the engine chart, pre-commit, pr-size, commit-lint. A worker could widen the policy's exclusions until the report is clean; the reviewer checks the namespace list against task 2's note.
- **Merge gate.** Human reviewer (@paruff) with security review; no self-merge; never auto-merge.
- **Out-of-scope guard.** Only `platform/policies/`, the engine's `platform/apps/` folder (after D1), `tests/kyverno/`, the new script, `docs/`. No `.github/workflows/`, no system namespaces, no agent settings, no hand changes on the cluster.
