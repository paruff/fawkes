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

## Design note (task 2, 2026-12-19)

D1 = A (owner, 2026-12-18): Kyverno, `verifyImages`.

- **Trust root: the key, not keyless.** The pipeline signs with `cosign sign --key` and `--tlog-upload=false`
  (`platform/apps/tekton/golden-path-pipeline.yaml`, task `sign-and-sbom`). Keyless needs a Rekor entry and an OIDC
  issuer decision, and the pipeline deliberately keeps digests out of the public log. The policy therefore carries the public key
  in `platform/apps/tekton/cosign.pub` with `rekor.ignoreTlog: true` and `ctlog.ignoreSCT: true`. The signing key itself stays in OpenBao
  (`fawkes/cosign-signing-key`); only the public half goes in Git.
- **Images covered:** `ghcr.io/paruff/*`, the images the golden-path pipeline builds. Anything else (Argo CD, Kyverno, AKS-managed images) is not matched, so Audit cannot flag a platform image.
- **Namespaces:** `staging` and `prod` only (match by name, not by exclusion). `kube-system`, `argocd`, `kyverno`, `tekton-*`, `tekton-pipelines`, `openbao`
  and `fawkes` are never matched. The reviewer checks the policy's namespace list against this list.
- **Registry credentials (stop rule):** the golden-path packages on ghcr.io are private (#2601), so Kyverno needs an image pull secret to read the signatures. Kyverno takes
  `imageRegistryCredentials.secrets`; the Secret must be created by External Secrets from OpenBao, never by hand. Until it exists, Audit reports every image as an error, not a violation.
- **Audit to Enforce:** start with `validationFailureAction: Audit`. Switch to `Enforce` (owner approval) when, for 24 hours across at least one nightly
  `golden-path-verification` run, the policy report has zero `fail` and zero `error` results for Python, Java and JavaScript images in `staging` and `prod`.
- **CLI test limit:** `kyverno test` contacts the registry for `verifyImages`. The offline test covers the unsigned image (denied) and a system namespace (skipped).
  "A signed golden-path image is admitted" needs a real signed image on private ghcr, so it is proved on the cluster by `scripts/validate-golden-path-admission.sh` (task 6), not by the CLI test.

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

## Deploying the policy (2026-12-19)

`platform/policies/` also holds seven Enforce rules and the namespace generate policies, so an Application on that whole folder would switch
them on across `fawkes-dev-aks` as a side effect of an Audit-only change. The signature policy moved to `platform/policies-audit/`,
with its own Application `kyverno-policies-audit` (generated by `path-based-applications`). `platform/policies/` stays undeployed until its own change.
After merge the owner re-runs `kubectl apply -k platform/bootstrap` (KL-14); then the policy report is read on the cluster.

## Verification Strategy

`tests/unit/test_kyverno_audit_policies_app.py` (red first: 4 failures) checks the Application path, that the folder holds only Audit policies, that the policy
is not in the Enforce folder, and that the ApplicationSet generates it. `kyverno test tests/kyverno/verify-images` still passes on the new path.
On the cluster after the apply: the Application is Synced and Healthy and `kubectl get clusterpolicy verify-golden-path-images` shows Audit.

## Admission check script (task 6, 2026-12-19)

`scripts/validate-golden-path-admission.sh` (picked up by the nightly's `validate-golden-path-*.sh` glob, so no workflow edit) reads the policy mode, runs a
server-side dry run of an unsigned image in `staging`, checks Kyverno can read ghcr.io and reads the policy report. Audit expects an admitted pod with a warning that names
the policy; Enforce expects a denial that names it. A report `fail` always fails the check; a report `error` and an unreadable registry are warnings in Audit, failures in Enforce.

Found on `fawkes-dev-aks` the same day: the dry run returned `ghcr.io ... DENIED: requested access to the resource is denied`, so Kyverno cannot read the private golden-path
packages. It needs an image pull secret (`imageRegistryCredentials` on the Kyverno chart, Secret from External Secrets) before Enforce is safe; without it every image errors.

## Verification Strategy

`tests/unit/test_kyverno_ghcr_pull_secret.py` (red first, 3 failures) checks the ExternalSecret's namespace, type and its own OpenBao key, and the chart value.
After merge and the owner's `put-secret.sh`: `kubectl get secret -n kyverno ghcr-pull-creds` exists, and the admission script's "Registry readable" check passes.

Security note for the reviewer: this adds `kyverno` to the namespaces the `openbao` ClusterSecretStore serves (`clustersecretstore.yaml`). The store's
role can read all of `secret/`, so any ExternalSecret later added in `kyverno` could read any key; the reviewer should check that the namespace holds only this ExternalSecret.

## Tag references (2026-12-20)

The admission check's policy-report step found a `fail` on `fawkes-dev-aks`: `missing digest for ghcr.io/paruff/python-fawkes-path:4b153b5`.
The policy had `verifyDigest: true`, but the golden-path Deployments reference version tags, so every legitimate image failed and the report could never be clean.
Audit now sets `verifyDigest: false` and keeps `mutateDigest: false` (mutation rewrites live Pods; Audit must not). The signature is still verified on the digest the tag
resolves to at admission. Whether to pin by digest, or to have Kyverno mutate tags to digests, is a decision for the Enforce change, not this one.

## Verification Strategy

`tests/unit/test_kyverno_audit_policies_app.py::test_tag_pinned_golden_path_images_are_not_failed_for_having_no_digest` (red first), the Kyverno CLI test, then on the cluster after Argo CD
syncs: the policy report shows no `missing digest` result and `scripts/validate-golden-path-admission.sh` passes its report step.

## Follow-up: switch to Enforce (2026-12-22, owner approval)

The owner approved the switch on 2026-12-22. `platform/policies-audit/verify-golden-path-images.yaml` now sets
`validationFailureAction` and `failureAction` to `Enforce`; nothing else changes. The folder and the Application keep
their `-audit` names, because renaming them edits an Argo CD Application manifest, which needs a separate ask.
Argo CD applies it after merge; nothing is applied by hand.

**Merge conditions (not yet met when this was written):**
1. The plan's own criterion: zero `fail` and zero `error` for Python, Java and JavaScript images in `staging` and `prod` for 24 hours,
   across one nightly `golden-path-verification`. The three services were rebuilt on 2026-12-21 (about 23:00 UTC), so the earliest
   honest read is the nightly of 2026-12-22 03:01 UTC and a report check after 23:00 UTC that day.
2. `ghcr.io/paruff/beta-check-fawkes-path:10c2f32`, running in `staging` and `prod`, is signed only in cosign 3's new bundle format,
   which Kyverno 1.19 cannot read. Under Enforce its next pod start is denied. Rebuild it, scale it away, or accept the denial.

**Verification:** `pytest tests/unit/test_kyverno_audit_policies_app.py` (red first, now expects Enforce). After the sync:
`kubectl get clusterpolicy verify-golden-path-images` shows Enforce, and `scripts/validate-golden-path-admission.sh` expects a denial that names the
policy (the dry-run probe now needs `golden-path-verifier-admission-probe`, applied 2026-12-21). **Revert:** `git revert` this commit; Argo CD returns the policy to Audit.
