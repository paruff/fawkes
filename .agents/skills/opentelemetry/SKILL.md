---
name: opentelemetry
description: 'Add OpenTelemetry to a Fawkes Python service: FastAPI instrumentor, custom spans, gen_ai attributes, metric naming, collector config'
license: MIT
compatibility: opencode
when_to_use:
- instrumenting a Python service with OpenTelemetry
- adding gen_ai spans or metrics
when_not_to_use:
- instrumenting Tekton pipelines (use tekton-otel-instrument)
- setting up observability end to end (use obs-bootstrap)
inputs:
  service_dir:
    type: path
    description: services/ directory being instrumented
outputs:
  instrumented_service:
    type: diff
    description: service with OTEL packages, instrumentor, spans and named metrics
escalation: If the collector config or an OTEL package cannot be validated, report it instead of marking the service instrumented
---

# OTEL — Fawkes

## Process

1. Add the OTEL packages to `requirements.txt`.
2. Instrument the FastAPI app, then add custom spans; use the `gen_ai.*` attributes for model calls.
3. Name metrics `<service>_<noun>_total` or `<service>_<noun>_seconds`, and send them through the collector config.
4. Run the commands under "Validate".

## Reference

Add to `requirements.txt`:

```
opentelemetry-sdk>=1.20.0
opentelemetry-instrumentation-fastapi>=0.41b0
```

FastAPI auto-instrument:

```python
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

app = FastAPI()
FastAPIInstrumentor.instrument_app(app)
```

Custom span:

```python
from opentelemetry import trace

tracer = trace.get_tracer(__name__)
with tracer.start_as_current_span("operation") as span:
    span.set_attribute("key", value)
```

gen_ai.\* attributes: `gen_ai.operation.name`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`

Metric naming: `<service>_<noun>_total` (counter), `<service>_<noun>_seconds` (histogram)

Collector config: `platform/apps/opentelemetry/collector.yaml`

Validate:

```bash
cd services/SVC && python -c "from opentelemetry import trace; print('OK')"
python -c "import yaml; yaml.safe_load(open('platform/apps/opentelemetry/collector.yaml'))"
```
