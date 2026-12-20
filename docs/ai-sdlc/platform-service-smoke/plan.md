# Plan: smoke tests that check platform services answer, not only that pods are Ready

Step 3 of #3113 (epic #1805, AC-BETA-01 and 05). The 2026-12-15 inventory found 21 of 45 workloads outside
`kube-system` that no smoke test names. This PR adds the first batch, highest risk first.

`tests/smoke/test_platform_services.py` reaches each service through the API server's service proxy
(`kubectl get --raw /api/v1/namespaces/<ns>/services/<svc>/proxy<path>`), so it needs no port-forward, exec,
RBAC change or new resource. It checks content, not just readiness:

- OpenBao: `/v1/sys/seal-status` says initialized and not sealed.
- Prometheus: `/-/ready`, and `up` returns at least one sample.
- Argo CD server: `/api/version` returns a version.
- External Secrets: every ExternalSecret and ClusterSecretStore is Ready.
- cert-manager: every Certificate is Ready; the webhook has a CA bundle.
- Argo Rollouts: at least one Rollout exists and none is not Healthy.

The proxy does not reach Dex on AKS (504 although sign-in works), so Dex is checked over the public host in #3133.

## Verification Strategy

- Run read-only against `fawkes-dev-aks` on 2026-12-15: 7 pass. `test_every_certificate_is_ready` failed for real:
  `fawkes/smart-alerting-tls` cannot issue (Let's Encrypt refuses `smart-alerting.fawkes.local`). It is marked
  strict `xfail` and tracked in #3134, so it turns into a failure the day it is fixed and the marker must go.
- Still open for #3113: workloads not yet named (Tekton webhooks and resolvers, CloudNativePG, Weaviate, Chaos Mesh),
  the post-apply workflow (needs owner approval), and proof that a broken service turns the job red on a throwaway.
