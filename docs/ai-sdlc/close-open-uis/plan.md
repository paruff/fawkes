# Plan: close the two unauthenticated Ingresses and guard against new ones (#3052, tasks 1 and 3)

Traces to #3052 (Beta B1) and its Goal 2 plan (`docs/ai-sdlc/aks-sign-in/plan.md`, PR #3256), approved by the
owner on 2026-12-18. The #2437 rule: nothing on a shared cluster is reachable from the internet without HTTPS and a
sign-in, or, for a machine endpoint, its own authentication.

Read on `fawkes-dev-aks` (2026-12-18): Ingress `fawkes/space-metrics` (`space-metrics.127.0.0.1.nip.io`, no TLS) and
Ingress `fawkes/smart-alerting` (`smart-alerting.fawkes.local`, self-signed TLS) sit on the public ingress-nginx
load balancer. Neither API has a sign-in, and a request with the right `Host` header reaches either one.

Change: delete `platform/apps/space-metrics/ingress.yaml` (and its kustomization entry) and
`services/smart-alerting/k8s/ingress.yaml`. Both Applications prune, and the `smart-alerting-tls` Certificate is
owned by its Ingress, so Argo CD and Kubernetes garbage collection remove the live objects. Nothing reads either
host: `scripts/validate-at-e2-009.sh` already uses the in-cluster Service URL. The space-metrics README now says how
to reach the API (port-forward or the Service).

Task 2 (SonarQube `monitoringPasscode`) is a separate PR. SonarQube is not deployed on either cluster, so the
committed value was never live.

## Verification Strategy

- `tests/unit/test_shared_cluster_ingresses.py` (new): reads every path-sourced Application in the bootstrap
  ApplicationSets plus `fawkes-networking`, collects the manifests Argo CD applies, and fails on any Ingress without
  TLS or with a host outside the allowlist (today only `hooks.platform.ufawkes.dev`). It was red first on exactly
  `space-metrics` (no TLS) and `smart-alerting` (host not allowed), and is green after the deletions. A scanner
  self-check fails if the webhook Ingress is not found, so an empty scan can't pass silently.
- `tests/unit/test_smart_alerting_deploy.py`: `test_smart_alerting_has_no_ingress` added; the `.local` issuer check
  now applies to any Ingress that exists. Related unit tests: 41 passed.
- `kubectl kustomize platform/apps/space-metrics` renders.
- After Argo CD syncs, on `fawkes-dev-aks`: `kubectl get ingress -A` lists neither host; `space-metrics` and
  `smart-alerting` stay Synced and Healthy.
