# Plan: the verifier's read access, in Git and wide enough for its checks

Owner-approved on 2026-12-15 ("approve RBAC for golden-path-verifier get and list grants"). Traces to #3113 (post-apply
smoke tests, epic #1805, AC-BETA-01 and 05) and the failing `Detect Bootstrap Drift` workflow.

`fawkes/golden-path-verifier` is the account `GOLDEN_PATH_KUBECONFIG` logs in as. Its live `ClusterRole` was applied by
hand with no manifest in Git, and could not read AppProjects or ApplicationSets (so `kubectl diff` of
`platform/bootstrap` has failed on every run since the workflow was added) or most of what the platform smoke tests read.

New `docs/runbooks/golden-path-verifier/read-rbac.yaml`, following the repo's existing pattern for this account
(`portforward-rbac.yaml`: reviewed in Git, applied by the owner, not synced by Argo CD):

- The ClusterRole keeps every rule the live one has and adds `get` and `list` on: appprojects, applicationsets, namespaces,
  statefulsets, ingresses, externalsecrets, clustersecretstores, certificates, validatingwebhookconfigurations, eventlisteners,
  customresourcedefinitions.
- A Role in `argocd` for `configmaps` only (the smoke test reads `argocd-cm`), not a cluster-wide ConfigMap grant.
- The ClusterRoleBinding as it is live. No secrets, no write verbs; the one Secret it may read stays in `portforward-rbac.yaml`.

This PR changes no cluster. The owner applies it (diff first). Revoke by applying the previous version of the file.

## Verification Strategy

- `tests/unit/test_verifier_read_rbac.py` (7 tests) written red first (the file did not exist), now green: read-only verbs,
  nothing that was readable is lost, the added reads are granted and nothing beyond them, no secrets, ConfigMaps only in
  `argocd`, both bindings to the verifier only.
- `kubectl apply --dry-run=server` against `fawkes-dev-aks` (changes nothing): ClusterRole configured, ClusterRoleBinding unchanged
  (matches live), Role and RoleBinding created.
- After the owner applies it: `Detect Bootstrap Drift` runs past the first AppProject, and the "Check permissions" step of the
  AKS smoke workflow (#3143) passes. Both can be checked with `kubectl auth can-i ... --as=system:serviceaccount:fawkes:golden-path-verifier`.

## Batch 2: the reads the AKS smoke report files need (#3485)

Owner-approved on 2026-12-22 ("Open the PR"). #3493 runs the 9 ungated AKS smoke files as a report; on AKS 13 of its 18
failures were the verifier being refused a read (branch run 51085276125).

- The ClusterRole adds `get` and `list` on: nodes, daemonsets, poddisruptionbudgets, horizontalpodautoscalers,
  clusterissuers, servicemonitors, prometheusrules, pipelines (tekton.dev), storageclasses, volumesnapshotclasses.
- ConfigMaps become readable in `ingress-nginx` and `monitoring` too, each through its own Role, still never cluster-wide.
- A Role in `fawkes` gives `get` on `pods/log` only, for the Tekton test that reads the interceptor's logs.
- Still no secrets and no write verbs. Out of scope: `pods/exec` for the Postgres TLS check (the verifier stays
  read-only, so that check needs another method) and the per-cluster xfail in `test_prometheus_stack.py`.

This PR changes no cluster. The owner applies it (diff first). Revoke by applying the previous version of the file.

### Verification Strategy

- `tests/unit/test_verifier_read_rbac.py` written red first (4 tests failed: the new reads, the exact grant set,
  ConfigMap namespaces, pod logs only in `fawkes`), now green, with new checks that every Role has its binding and no
  Role grants more than ConfigMaps or pod logs.
- After the owner applies it: the next AKS smoke run's report step (`aks-smoke-report-<run>`) shows none of the
  "forbidden" failures, which can also be checked with
  `kubectl auth can-i list nodes --as=system:serviceaccount:fawkes:golden-path-verifier`.
