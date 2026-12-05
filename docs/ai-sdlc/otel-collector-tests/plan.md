# Plan: OpenTelemetry collector checks split into config tests and live checks

KL-19. `opentelemetry-deployment.feature` (21 scenarios, about 530 lines of steps) mixed two kinds of check, so it is
split by what each one needs:

- Configuration scenarios (pipelines, receivers, exporters, processors, ports, k8sattributes) are facts about the Helm
  values embedded in `platform/apps/opentelemetry/otel-collector-application.yaml`. They become
  `tests/unit/test_otel_collector_config.py` (21 tests), which run in CI with no cluster. Beyond the old scenarios it checks
  that every component a pipeline names is defined (a typo otherwise only shows when the collector refuses to start),
  that every pipeline starts with `memory_limiter` and ends with a batcher, that exporter namespaces match where
  Loki and Tempo are deployed, that exporters retry and queue, and that the collector's RBAC is read-only.
- Runtime scenarios become `tests/smoke/test_otel_collector.py` (9 read-only tests, `make test-live`): Application Synced and
  Healthy, a ready collector on every node, the service ports, the health endpoint, each exporter backend Service
  existing, Prometheus accepting remote write, and the deployed pipelines and exporter endpoints equal to the
  repository's (drift check).

Stale in the old feature: the Application is in `argocd`, not `fawkes`, and the DaemonSet is named
`otel-collector-opentelemetry-collector-agent`.

Found, not fixed (strict `xfail`): `memory_limiter.limit_mib` is 800 but the container's memory limit is 768Mi, so the
kernel kills the pod before the limiter can shed load. Lower `limit_mib` (about 80% of the limit) or raise the limit.

Not ported: "the sample application generates traces" and "OTLP receivers accepting connections" (need traffic
generated against the cluster; not read-only).

## Verification Strategy

- Static: 21 pass, 1 xfail. Mutating the Application (remote-write path, Tempo port, an undefined processor, metrics
  routed to the Tempo exporter) failed four of them; restored.
- Live: 9 pass on `fawkes-dev-aks`. Pointing the namespace at `kube-system` failed 5; restored.
