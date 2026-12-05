# Plan: Prometheus stack checks move from BDD to the live smoke tier

KL-19. `prometheus-stack-deployment.feature` (22 scenarios, about 790 lines of steps) runs against a cluster, so it is
kept as real checks in plain pytest in `tests/smoke/` (`make test-live`), not as Gherkin. It never ran in CI.

`tests/smoke/test_prometheus_stack.py` (29 tests plus 1 expected failure, read-only) checks: namespace Active; the `prometheus-stack` and
`grafana-dashboards` Applications Synced and Healthy; Prometheus, Alertmanager, operator, Grafana, kube-state-metrics and
node-exporter pods Running and Ready; Prometheus storage a Bound volume of at least 20Gi; no Ingress anywhere routes to
Grafana or Alertmanager; the Prometheus API answers; Alertmanager has a route and receivers; ten required scrape jobs
are up (Prometheus, Alertmanager, operator, kube-state-metrics, node-exporter, kubelet, apiserver, Argo CD, the shared
Postgres cluster, the OTel collector); one node-exporter per node; kube-state-metrics series exist.
Prometheus and Alertmanager are read through the Kubernetes API-server service proxy: no port-forward, no credentials.

Running it against the dev cluster showed the old scenarios were stale: the Application lives in the `argocd` namespace
not `fawkes`; the ServiceMonitors `argocd-server-metrics`, `postgresql-metrics` and `otel-collector-metrics` do not
exist under those names (Argo CD is scraped as `argocd-server`, Postgres via the CloudNativePG PodMonitor
`fawkes/db-shared-dev`, OTel as the collector agent job), so the test asserts the scrape jobs that matter.

Found, not fixed: the `backstage` scrape target is permanently down (`/metrics` returns HTML, so Backstage's Prometheus
endpoint is not enabled). Pinned by a strict `xfail` on "every scrape target is up".

Not ported: Grafana login, default datasource, imported dashboards (need the admin password; not read-only without
reading a Secret), and scrape of ServiceMonitors by name. Nothing is applied or changed by these tests.

## Verification Strategy

- 29 pass, 1 xfail against `fawkes-dev-aks`. Pointing the namespace at `kube-system` failed 23; restored.
