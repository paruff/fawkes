# Plan: Argo CD checks move from BDD to the live smoke tier

KL-19. `argocd-deployment.feature` and `argocd_bootstrap.feature` (15 scenarios, about 610 lines of steps) are genuinely
live: they run `kubectl` against a cluster. They are real checks, so they are kept, as plain pytest in `tests/smoke/`
(run by `make test-live`), not as Gherkin. They were never run in CI.

`tests/smoke/test_argocd.py` (15 tests, read-only) checks: namespace Active; the four deployments and the application
controller fully ready; every pod Running and Ready; UI ingress host and class; `argocd-server` ClusterIP on 80 and 443;
the initial admin password in a secret; the three core CRDs established; and every Application Synced and Healthy.

Run against the live dev cluster, it showed two of the old scenarios were stale:
- The bootstrap feature named root applications `fawkes-app`, `fawkes-infra` and `platform-bootstrap`. None exist. The
  test asserts something stronger: all 23 Applications that do exist are Synced and Healthy.
- "All deployments have CPU and memory limits" is false: `argocd-applicationset-controller` has no requests or limits.
  Pinned by a strict `xfail` (and an exact-list assertion) so setting them turns it green.

Not ported: login with the argocd CLI and UI reachability over HTTP (need credentials and network access to the
ingress; not read-only). Nothing is applied or changed by these tests.

## Verification Strategy

- 15 pass, 1 xfail against `fawkes-dev-aks`. Pointing the namespace at `kube-system` (cluster tests cannot be mutated
  safely) failed 11 of them; restored.
