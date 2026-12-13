# Plan: Retire the Fluent Bit → OpenTelemetry Collector move (Civo observability)

**Traces to:** ADR-035 (`docs/adr/ADR-035 Log Storage Migration from OpenSearch to Loki.md`), fawkes#2644

## Context

ADR-035 chose the OpenTelemetry Collector as the **sole** log collection path
("no Fluent Bit"). The platform-side cutover was done (`platform/apps/opentelemetry/`),
but active Civo artifacts still shipped Fluent Bit: a 401-line DaemonSet, Fluent-Bit
alerts, and docs that told operators to deploy it. This retires those stragglers so the
repo no longer advertises or configures a collector the platform does not run.

## Changes

1. **Delete** `platform/observability/civo/fluent-bit-config.yaml` — Fluent Bit
   DaemonSet, ConfigMap, RBAC, Service, and parser config (401 lines).
2. **`platform/observability/civo/alerts.yaml`** — retarget the `civo.logging` group to
   OpenTelemetry Collector internal metrics:
   - `CivoFluentBitDown` → `CivoOtelCollectorDown` (`up{job="otel-collector"}`)
   - `CivoHighLogVolume` → `rate(otelcol_receiver_accepted_log_records[5m])`
   - `CivoLogForwardingFailing` → `rate(otelcol_exporter_enqueue_failed_log_records[5m])`
   - Runbook URLs point at OpenTelemetry Collector troubleshooting.
3. **`platform/observability/civo/README.md`** — replace every Fluent Bit section
   (architecture diagram, configuration, deployment steps, troubleshooting, cost,
   performance, RBAC, references) with the equivalent OpenTelemetry Collector details
   taken from `platform/apps/opentelemetry/otel-collector-application.yaml`.
4. **`platform/apps/README.md`** — drop Fluent Bit from the directory tree and the
   Observability component table.
5. **`docs/runbooks/epic-1-architecture-diagrams.md`** — drop Fluent Bit from the list
   of deployed observability applications.
6. **`docs/adr/ADR-035 …`** — point the "later replaced by" note at
   `platform/apps/opentelemetry/README.md` instead of the retired Fluent Bit README.

Intentionally **not** changed: `platform/apps/fluent-bit/README.md` (already a
reference-only stub), ADR-011 (superseded, kept for history),
`platform/apps-deferred/opensearch/` (deferred). These are historical, not active config.

## Verification Strategy

Two tiers: everything CI can prove on the diff, and what can only be proven on a live
Civo cluster with Prometheus scraping the collector.

### Tier 1 — provable in CI / locally on this PR

| Criterion | Evidence | How |
| --------- | -------- | --- |
| Artifact chain intact | `Artifact Chain` check passes; this plan ships in the same diff | `bash scripts/check-artifact-chain.sh origin/main HEAD` |
| Manifests still valid | `alerts.yaml` parses as one or more YAML documents | `python3 -c "import yaml; list(yaml.safe_load_all(open('platform/observability/civo/alerts.yaml')))"` |
| No Fluent Bit config remains | grep finds no `fluentbit_` metric, `app: fluent-bit`, `job="fluent-bit"`, or `fluent-bit-config` under the active Civo dir | `grep -rnE 'fluentbit_\|app: *fluent-bit\|job="?fluent-bit\|fluent-bit-config' platform/observability/civo/` (expect no output) |
| Deleted manifest is gone | The DaemonSet file no longer exists | `test ! -e platform/observability/civo/fluent-bit-config.yaml` |
| Docs render | `Validate MkDocs configuration` job and `validate-and-scan` pass | CI jobs on this PR |
| Lint/format/security | Pre-commit base + platform + YAML lint jobs pass | CI `Pre-commit · Base`, `Pre-commit · Platform`, `YAML Linting` |
| Metric names are real | `otelcol_receiver_accepted_log_records` and `otelcol_exporter_enqueue_failed_log_records` are documented monotonic sums in the collector's internal telemetry (verified against upstream docs) | Cross-check vs OpenTelemetry Collector internal telemetry docs; both are counters, so `rate()` is the correct function |
| Commit message | Conventional Commits check passes | CI `📝 Conventional Commits Check` |

### Tier 2 — requires a live Civo cluster (out of scope for CI, run during rollout)

These cannot be proven from the diff; they validate the runtime behaviour the alerts
depend on. Record results in the rollout PR that first deploys this config.

| Criterion | Evidence | How |
| --------- | -------- | --- |
| Collector self-metrics are scraped | `otelcol_receiver_accepted_log_records` present with `cloud_provider="civo"` | Prometheus query: `count by (job) (otelcol_receiver_accepted_log_records{cloud_provider="civo"})` > 0 |
| Collector-down alert can fire | `up{job="otel-collector"}` series exists | Prometheus query: `up{job="otel-collector", cloud_provider="civo"}` returns one target per node |
| Forwarding-failure alert is meaningful | Failed-enqueue counter increments when Loki is unreachable | Scale Loki down briefly; observe `rate(otelcol_exporter_enqueue_failed_log_records[5m])` > 0, then restore |
| Logs still land in Loki | Logs from a test pod appear in Loki after deleting Fluent Bit | `kubectl run` a test logger; query Loki `{k8s_namespace_name="…"}` via Grafana Explore |
| No orphan resources | No `fluent-bit` DaemonSet/Service/SA lingers | `kubectl -n logging get ds,svc,sa -l app=fluent-bit` returns nothing |

> Note (scope honesty): the `Civo*` alerts filter on `cloud_provider="civo"`, matching
> every other series in this file. Whether the collector's PodMonitor path attaches that
> label is confirmed in Tier 2 against a live cluster, not asserted here.

## Rollback

Revert the PR. The deleted manifest and old alerts return verbatim from git history, so
rollback is a `git revert`, not a rebuild. Historical docs (ADR-011, deferred OpenSearch,
reference-only Fluent Bit README) are untouched and remain valid either way.
