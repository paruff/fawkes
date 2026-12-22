# Spike: DORA from a pipeline Fawkes doesn't run (#3179)

**Question:** can a CI/CD tool Fawkes doesn't run, starting with GitHub Actions, feed the DORA recording rules (ADR-038) through CDEvents and OpenTelemetry, so that a `dora:*` series moves?

**Answer so far:** yes for the rules. The end-to-end run from a real workflow is blocked on one owner decision: how a runner outside the cluster reaches the collector.

## What I checked (22 Dec 2026)

- **Rules.** The DORA rules (`platform/apps/prometheus/rules/dora.yml`) read only Argo CD and Tekton series. Nothing else feeds them yet.
- **Collector.** It has an OTLP receiver on 4317 (gRPC) and 4318 (HTTP), and a `prometheusremotewrite` exporter to Prometheus (`platform/apps/opentelemetry/otel-collector-application.yaml`). Both ports are cluster-internal. No ingress exposes them.
- **No CDEvents receiver.** The collector has no receiver for CDEvents. The simplest bridge is to send each CDEvent as an OTLP metric data point, carrying the event's fields as attributes.

## The mapping

| CDEvent | OTLP metric | Attributes | DORA key |
|---|---|---|---|
| `dev.cdevents.service.deployed.0.2.0` | `cdevents.service.deployed` (sum, monotonic) | `service`, `environment`, `outcome` | deployment frequency |
| `dev.cdevents.pipelinerun.finished.0.2.0` | `cdevents.pipelinerun.duration` (histogram, seconds) | `pipeline`, `outcome` | lead time (same proxy as Tekton today) |
| `dev.cdevents.incident.detected` / `resolved` | later | | change failure rate, time to restore |

Prometheus receives `cdevents_service_deployed_total` after the remote-write name translation.

## What the rules side proves

[`spike-rules.yml`](spike-rules.yml) adds two rules: deployments per service and environment over 30 days, and production deployment frequency per day. [`spike-rules-test.yml`](spike-rules-test.yml) feeds 24 successful production deploys over two days, plus failed and staging deploys. The test checks the series moves from 0 to 0.8 a day (24 / 30) and ignores the others.

```
$ promtool test rules spike-rules-test.yml
  SUCCESS
```

**Negative control:** dropping the `environment="production"` filter makes the same test fail (got 4 instead of 0.8), so the test does tell the environments apart.

## Two findings for the build

1. **Temporality.** A workflow run can't keep a running counter, so it sends a delta of 1 per deploy. `prometheusremotewrite` drops delta sums, so the collector needs the `deltatocumulative` processor in its metrics pipeline before these series reach Prometheus.
2. **Reaching the collector.** GitHub's hosted runners can't reach 4318. It's cluster-internal, and AKS accepts API calls only from authorized IPs, as found on the acceptance run on 21 Dec. The workflow side is one `curl` with an OTLP/HTTP JSON body, so the open question is only where it sends it.

## Open question for the owner

How should a pipeline outside the cluster reach the collector?

1. An ingress for OTLP/HTTP on the collector with a bearer token from OpenBao: reachable by any adopter's CI.
2. Only from the self-hosted `fawkes-lan` runner for now, which proves the path without exposing anything.

Recommendation: option 2 for the spike's end-to-end run, and option 1 as the 1.0 design, since AC-CP-03 is about adopters' own CI.

## Next steps once answered

1. Add `deltatocumulative` to the collector's metrics pipeline.
2. Write a test workflow that sends a `service.deployed` event per run.
3. Check the series moves in Prometheus on fawkes-dev-aks, then move the two rules into `dora.yml`, with this test beside the existing ones in `tests/prometheus/`.
