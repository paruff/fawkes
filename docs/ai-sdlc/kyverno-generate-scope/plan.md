# Plan: namespace generate policies skip platform namespaces (#2520)

The four namespace generate policies in `platform/policies/generation-policies.yaml` excluded
different, incomplete lists of platform namespaces. The NetworkPolicy one allows egress only to
DNS and the same namespace, so a platform namespace that Argo CD creates after Kyverno (for
example `argocd`, `cert-manager` or `monitoring`) would lose the API server, GitHub and ACME.

Approach 2 from the issue: one exclude list, the same in all four policies, naming every
namespace that `platform/apps/` creates plus the cluster's own and `argocd`. Approach 1 (an
opt-in tenant label) needs the golden-path Applications to label their namespaces, which means
changing Argo CD Application manifests, so it is left for the owner.

- `vault` is replaced by `openbao`, as the owner asked in the issue on 2026-12-01.
- `fawkes` stays covered by the NetworkPolicy rule only, because #3263 applies the default-deny
  policy there on purpose (owner's choice, 2026-12-19). The other three rules exclude it.
- A new unit test reads `platform/apps/` (Namespace objects, and Applications with
  `CreateNamespace=true`), and fails if any of those namespaces is missing from a policy's list,
  if the four lists differ apart from that `fawkes` exception, or if a list names a namespace nothing creates.
- Tenant namespaces are unchanged: `tests/kyverno/generate` still checks that `team-a` gets all
  four objects.

Not in this PR: the Vault agent annotations in `mutation-policies.yaml` and on the generated
ServiceAccount (the owner's comment on the issue). `tests/kyverno/mutate` expects them, so removing
them is its own change.

## Verification Strategy

```bash
uv run --no-project --python 3.13 --with pytest --with pyyaml \
  python -m pytest -q tests/unit/test_kyverno_generate_scope.py
kyverno test tests/kyverno        # Kyverno CLI v1.19.2, as in the Makefile
kyverno apply platform/policies/generation-policies.yaml --resource <monitoring and team-b-staging Namespaces>
```

- Red first: 3 of the 4 new tests failed on `main` (three different lists, 15 platform
  namespaces not excluded, `vault` excluded although nothing creates it).
- Green: 4 passed. `kyverno test tests/kyverno`: 18 passed, 0 failed.
- `kyverno apply` with a `monitoring` and a `team-b-staging` Namespace: on `main`, `monitoring` got
  the NetworkPolicy and ServiceAccount; with this change it gets nothing, and `team-b-staging`
  gets all four objects both times. After merging #3263, `fawkes` gets only the NetworkPolicy.
- Not verified on a cluster: no cluster with Kyverno is reachable from this session.
