# Plan: platform smoke tests run after every apply and nightly

Step 4 of #3113 (epic #1805, AC-BETA-01 and 05). The owner approved the workflow on 2026-12-15 ("approval step 4").
Steps 2 and 3 added the checks (`tests/smoke/test_argocd.py`, `test_platform_services.py`, `test_platform_workloads.py`);
nothing ran them against AKS after a deploy, so a service that is Ready but not answering went unnoticed (Dex, #3052).

New `.github/workflows/aks-smoke-tests.yml`:

- Triggers: `workflow_run` of "CI-Gated Terraform Apply" on `main` (only when it concluded `success`), nightly at 04:30 UTC
  (after golden-path-verification), and manual.
- Self-hosted runner `[self-hosted, fawkes-lan]` with `GOLDEN_PATH_KUBECONFIG`, the same way golden-path-verification
  reaches AKS. Read-only: `contents: read`, the tests only `get`, services are reached through the API server's service proxy.
- `timeout-minutes: 15`, DORA job-start and job-finish timestamps, actions pinned to SHAs.
- A "Check permissions" step runs `kubectl auth can-i get ...` for every read the tests make and fails with the list of
  what is missing, instead of an opaque pytest error.

## Dependency that needs the owner (RBAC)

The kubeconfig's account is `fawkes:golden-path-verifier`. Checked on 2026-12-15, it cannot `get`: namespaces,
statefulsets, configmaps and ingresses in `argocd`, ExternalSecrets, ClusterSecretStores, Certificates,
ValidatingWebhookConfigurations, Tekton EventListeners, CustomResourceDefinitions. Until a read-only grant exists,
every run of this workflow ends red at "Check permissions" with that list. That is the intended behaviour (never a
false green) but it means the workflow adds a red run to every apply until the grant is made. The same account
lacks `appprojects` and `applicationsets`, which is why `Detect Bootstrap Drift` has never passed. The live
`ClusterRole/golden-path-verifier` was applied by hand and is not in Git. RBAC changes need the owner's approval, so
this PR does not change them.

## Verification Strategy

- `tests/unit/test_aks_smoke_workflow.py` (9 tests) was written red first (the workflow did not exist) and is green: triggers,
  success-only after apply, bounded timeout, DORA timestamps, read-only permissions, SHA pins, secret-only kubeconfig, permission
  check before the tests, and the three smoke files.
- The "Check permissions" script was run as the verifier account (lists 10 missing reads, exits 1) and as an admin
  (passes).
- Not yet shown: a green run after a real apply (needs the RBAC grant), and that a broken service turns the job red
  (#3113 step 5, on a throwaway cluster).
- Follow-up (#3485), true reasons for what doesn't run on AKS: `tests/unit/test_aks_smoke_report_files.py`, written red first,
  checks that `test_smoke.py` is excluded for needing write access, and that the Azure checks (no `az` login) and the
  Alertmanager webhook check (Secret read and exec refused) skip for that reason. The verifier gets no new access.
