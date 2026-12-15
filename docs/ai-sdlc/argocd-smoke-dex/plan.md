# Plan: the Argo CD smoke test checks Dex and the real host

Step 2 of #3113 (post-apply smoke tests), epic #1805, supports AC-BETA-01 and 05. On 2026-12-15 Dex was
Running and Ready but never listened, and `tests/smoke/test_argocd.py` passed because it left Dex out and
only checked pod state. It also asserted a `nip.io` host, which fails on AKS.

Changes, all in `tests/smoke/test_argocd.py`:

- `argocd-dex-server` joins the deployments that must be fully Ready.
- New `test_dex_answers_with_its_issuer_over_the_public_host`: GET `<argocd-cm url>/api/dex/.well-known/openid-configuration`,
  expects 200 and `issuer == <url>/api/dex`. The API-server service proxy to Dex times out (504) on AKS, and a
  port-forward is not read-only friendly, so the real hostname is used, as the issue asks.
- The ingress test compares the host with the host in `argocd-cm`'s `url` instead of `argocd.127.0.0.1.nip.io`.

## Verification Strategy

- Against `fawkes-dev-aks` (read-only): the three new or changed tests pass; the old `nip.io` test failed there before the change.
- Not yet shown: red when Dex cannot listen. That is step 5 of #3113 and must be shown on a throwaway cluster, not shared AKS.
- Other results in the same run, not caused by this change: `space-metrics` is `Synced` but `Degraded` (its pinned image tag
  `70dcb58a` was never published) and one CRD check failed once on a transient API error.
