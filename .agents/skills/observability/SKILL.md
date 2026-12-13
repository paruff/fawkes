---
name: observability
description: Add OpenTelemetry to a Fawkes service (SDK init, FastAPI, gen_ai spans, metric names, DORA spans, dashboard) or emit telemetry for an agent invocation
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- adding observability to a service
- instrumenting a service with OpenTelemetry
- adding gen_ai spans or metrics
- adding telemetry to an agent
when_not_to_use:
- instrumenting Tekton pipelines (use tekton-otel-instrument)
- writing PromQL rules (use promql-rule-audit)
inputs:
  target:
    type: string
    description: the services/ directory being instrumented, or the agent invocation being observed
outputs:
  instrumented_service:
    type: diff
    description: service with OTel packages, SDK init, spans, named metrics and a dashboard
  agent_spans:
    type: list
    description: the agent.* spans and the log entry for an agent invocation
escalation: If the collector config or an OTel package cannot be validated, or a span cannot be emitted, report it instead of marking the work done
---

# Skill: Observability

Services send traces, metrics and logs through the OpenTelemetry collector to
Prometheus, Loki, Tempo and Grafana. The collector's Helm values are in
`platform/apps/opentelemetry/values.yaml`; local endpoints come up with
`make dev-up` (see `scripts/dev-up.sh`).

## Process

1. Set the environment variables, then initialise the SDK for the service's language.
2. Add custom spans; use the `gen_ai.*` attributes for model calls.
3. Name metrics as below and add a dashboard.
4. Run the checks under "Validate".

For an agent invocation instead, follow "Agent telemetry".

## 1. Environment

Add to `.env.example` (never to a committed `.env`), and to the service's
Kubernetes Secret for production with the in-cluster endpoint
`http://otel-collector.observability:4318`:

```
OTEL_SERVICE_NAME=your-service-name
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318
OTEL_TRACES_EXPORTER=otlp
OTEL_METRICS_EXPORTER=prometheus
```

## 2. SDK initialisation

**Python (FastAPI).** Add pinned versions of `opentelemetry-sdk`,
`opentelemetry-exporter-otlp` and `opentelemetry-instrumentation-fastapi` to
`requirements.txt` (exact `==` pins, ADR-034).

```python
import os
from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def configure_otel(app: FastAPI) -> None:
    provider = TracerProvider()
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"))))
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app)
```

**TypeScript (Node.js).** Import this file before all others:

```typescript
import { NodeSDK } from "@opentelemetry/sdk-node";
import { OTLPTraceExporter } from "@opentelemetry/exporter-trace-otlp-http";

const sdk = new NodeSDK({
  traceExporter: new OTLPTraceExporter({ url: process.env.OTEL_EXPORTER_OTLP_ENDPOINT }),
  serviceName: process.env.OTEL_SERVICE_NAME || "unknown-service",
});
sdk.start();
process.on("SIGTERM", () => sdk.shutdown());
```

**Go.** Create an `otlptracehttp` exporter from `OTEL_EXPORTER_OTLP_ENDPOINT`,
a `TracerProvider` with a batcher and `semconv.ServiceNameKey` from
`OTEL_SERVICE_NAME`, set it with `otel.SetTracerProvider`, and shut it down on exit.

## 3. Spans and metrics

```python
tracer = trace.get_tracer(__name__)
with tracer.start_as_current_span("operation") as span:
    span.set_attribute("key", value)
```

- Model calls: `gen_ai.operation.name`, `gen_ai.request.model`,
  `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`.
- Metrics: `<service>_<noun>_total` for counters, `<service>_<noun>_seconds`
  for histograms.
- DORA events, usually emitted from CI rather than the app:
  `deployment.started|completed|failed` (service, version, environment,
  commit_sha / duration_ms / error, rollback_triggered) and
  `incident.opened|resolved` (service, severity, trigger / duration_ms).
- No PII in span attributes: user IDs are fine, names and emails are not.

## 4. Dashboard

Add a dashboard JSON under `platform/apps/grafana/dashboards/` with at least
request rate, error rate %, p95 latency
(`histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))`)
and deployment frequency (`increase(deployments_total[1d])`).

## Validate

- `python -c "from opentelemetry import trace"` succeeds in the service's environment.
- After a test request, the span shows in Grafana Explore → Tempo under `OTEL_SERVICE_NAME`.
- After a deploy, the deployment span is visible.
- Startup time grows by less than 50 ms with the SDK enabled.

## Agent telemetry

An agent invocation emits these spans: `agent.invocation.started`,
`agent.skill.loaded`, `agent.finding.produced`, `agent.decision.made`,
`agent.invocation.completed`, and `agent.invocation.failed` on error.

| Attribute | Type | Description |
| --- | --- | --- |
| `agent.name`, `session_id`, `mode` | string | Which agent, session and mode (e.g. "pr-review") |
| `skill.name`, `skill.domain` | string | Skill loaded |
| `severity`, `category` | string | Finding severity (critical/high/medium/low) and category (architecture/test/security/quality) |
| `actionable`, `manual_review_needed` | boolean | Whether the finding needs action or human review; set accurately |
| `decision` | string | approve / request-changes / fail |
| `blocker_count`, `finding_count`, `total_skills_loaded`, `duration_ms` | int | Counts and timing |
| `error`, `stage` | string | On failure: the message and where it happened |

After the output, append one JSON object to `.agents/logs/YYYY-MM-DD.jsonl`
(git-ignored) with agent name, session_id, skills loaded, findings, decision
and blockers. The spans are the OTel form of the same events.
