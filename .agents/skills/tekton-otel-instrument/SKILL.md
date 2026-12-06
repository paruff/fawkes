---
name: tekton-otel-instrument
description: "Instrument Tekton Pipelines and Tasks with OpenTelemetry: trace propagation, span attributes and PipelineRun metrics"
---

# Skill: tekton-otel-instrument

## Purpose

Auto-instrument Tekton Pipelines/Tasks with OpenTelemetry. Adds trace context propagation, span attributes, and metrics for PipelineRun/TaskRun observability.

## When to Use

- Adding distributed tracing to CI/CD pipelines
- Correlating PipelineRun traces with application traces
- Measuring pipeline stage durations, queue times, resource wait
- Debugging pipeline performance bottlenecks

## Capabilities

1. **Sidecar Injection** — Add OTEL Collector sidecar to Task Pods
2. **Context Propagation** — Pass `traceparent`/`tracestate` between Tasks via Results/Params
3. **Span Attributes** — Standard attributes: `tekton.pipeline`, `tekton.task`, `tekton.pipelinerun`, `tekton.taskrun`
4. **Custom Metrics** — PipelineRun duration, TaskRun duration, queue time, resource wait
4. **Log Correlation** — Inject trace ID into structured logs
5. **Sampling Control** — Head/tail sampling via OTEL Collector config

## MCP Tools Used

- `kubernetes` (mcp-server-kubernetes): Patch Task/Pipeline specs
- `tekton-mcp-server`: Get Pipeline/Task definitions
- `opentelemetry` (if available): Collector config

## Prompt Template

```
You are a Tekton OpenTelemetry instrumentation expert. Instrument:

### Target
- Pipeline: <pipeline-name> (namespace: <ns>) — names and namespace must match `^[a-z0-9]([-a-z0-9]*[a-z0-9])?$`; if not, stop and report instead of generating YAML
- Tasks: <task1>, <task2>, ...
- OTEL Collector: <endpoint> (e.g., http://otel-collector:4317)

### Instrumentation Strategy

### 1. PipelineRun/TaskRun Labels (for trace correlation)
```yaml
# Added to PipelineRun metadata.labels
tekton.dev/trace-id: "{{traceID}}"
tekton.dev/span-id: "{{spanID}}"
```

### 2. Task Sidecar: OTEL Collector

```yaml
# Injected into each Task spec.sidecars
- name: otel-collector
  image: otel/opentelemetry-collector-contrib:0.100.0
  command: ["otelcol-contrib", "--config=/conf/collector.yaml"]
  volumeMounts:
  - name: otel-config
    mountPath: /conf
  env:
  - name: OTEL_EXPORTER_OTLP_ENDPOINT
    value: "http://otel-collector:4317"
```

### 3. Task Step Wrapper (inject trace context)

```yaml
# Each step gets pre/post commands
script: |
  #!/bin/bash
  set -euo pipefail

  # Extract trace context from env (injected by PipelineRun controller)
  export TRACEPARENT="${TEKTON_TRACEPARENT:-}"
  export TRACESTATE="${TEKTON_TRACESTATE:-}"

  # Start span for this step
  otel-cli span start --name "{{task.name}}.{{step.name}}" \
    --attribute "tekton.pipeline={{pipeline.name}}" \
    --attribute "tekton.task={{task.name}}" \
    --attribute "tekton.pipelinerun={{pipelinerun.name}}" \
    --attribute "tekton.taskrun={{taskrun.name}}"

  # Original step script
  {{original_script}}

  # End span
  otel-cli span end --status ok
```

### 4. Results for Trace Propagation

```yaml
# Task results to pass trace context to next task
results:
- name: traceparent
  description: "W3C traceparent for downstream tasks"
  value: $(steps.inject-trace.context.outputs.traceparent)
- name: tracestate
  description: "W3C tracestate for downstream tasks"
  value: $(steps.inject-trace.context.outputs.tracestate)
```

### 5. Pipeline-Level Trace Initiation

```yaml
# First task in pipeline creates root span
- name: init-trace
  taskRef:
    name: init-trace
  params:
  - name: service-name
    value: "{{pipeline.name}}"
```

### OTEL Collector Config (ConfigMap)

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: otel-collector-config
  namespace: tekton-pipelines
data:
  collector.yaml: |
    receivers:
      otlp:
        protocols:
          grpc:
          http:
    processors:
      batch:
      memory_limiter:
        check_interval: 1s
        limit_mib: 512
      # Tail sampling: keep errors, sample successes
      tail_sampling:
        decision_wait: 30s
        num_traces: 50000
        expected_new_traces_per_sec: 100
        policies:
          - name: errors
            type: string_attribute
            string_attribute:
              key: "status.code"
              values: ["ERROR"]
          - name: slow
            type: latency
            latency:
              threshold_ms: 5000
          - name: probabilistic
            type: probabilistic
            probabilistic:
              sampling_percentage: 10
    exporters:
      otlp:
        endpoint: "tempo:4317"
        tls:
          insecure: true
      logging:
        loglevel: debug
    service:
      pipelines:
        traces:
          receivers: [otlp]
          processors: [memory_limiter, batch, tail_sampling]
          exporters: [otlp, logging]
```

### Auto-Instrumentation via MutatingWebhook (Advanced)

```yaml
# MutatingWebhookConfiguration to inject sidecar + env vars
# Requires: cert-manager, webhook certs
# Adds to every TaskRun Pod:
# - otel-collector sidecar
# - TEKTON_TRACEPARENT, TEKTON_TRACESTATE env vars
# - Volume mount for otel config
```

### Generated Attributes (per span)

| Attribute | Value |
|-----------|-------|
| tekton.pipeline | pipeline name |
| tekton.pipelineRun | pipelinerun name |
| tekton.task | task name |
| tekton.taskRun | taskrun name |
| tekton.step | step name |
| tekton.pipelineRunUID | pipelinerun UID |
| tekton.taskRunUID | taskrun UID |
| ci.system | "tekton" |
| ci.pipeline.name | pipeline name |
| ci.pipeline.run | pipelinerun name |

### Output Format

```
## Tekton OTEL Instrumentation: <pipeline-name>

### Modified Resources
- Pipeline: <name> (added init-trace task, trace propagation params)
- Tasks: <list> (added otel-collector sidecar, step wrappers, results)
- ConfigMap: otel-collector-config (namespace: tekton-pipelines)

### Trace Flow
```
PipelineRun → init-trace (creates root span)
  → Task A (child span, passes traceparent via Result)
    → Step 1 (span)
    → Step 2 (span)
  → Task B (child span, receives traceparent from Task A Result)
    → Step 1 (span)
  → Task C (child span)
```

### Metrics Emitted
| Metric | Type | Description |
|--------|------|-------------|
| tekton.pipelinerun.duration | Histogram | PipelineRun wall time |
| tekton.taskrun.duration | Histogram | TaskRun wall time |
| tekton.taskrun.queue_time | Histogram | Time from PipelineRun start to TaskRun start |
| tekton.step.duration | Histogram | Step execution time |
| tekton.step.errors | Counter | Step failures |

### Verification
```bash
# Check spans in Tempo/Grafana
# Query: {service.name="tekton-pipeline"}

# Check metrics in Prometheus
rate(tekton_taskrun_duration_seconds_sum[5m])
```

### Files Generated

- platform/apps/tekton/instrumentation/otel-sidecar.yaml
- platform/apps/tekton/instrumentation/collector-config.yaml
- platform/apps/tekton/instrumentation/mutating-webhook.yaml (optional)
```

## Workflow
1. Read target Pipeline + Tasks
2. Generate OTEL Collector ConfigMap
3. Patch each Task: add sidecar, wrap steps, add trace results
4. Patch Pipeline: add init-trace task, trace propagation params
5. Apply ConfigMap + mutated resources
6. Verify spans appear in Tempo/Grafana

## Example Usage
```
/tekton-otel-instrument --pipeline my-app-pipeline --namespace fawkes
/tekton-otel-instrument --pipeline my-app-pipeline --collector http://otel-collector:4317 --webhook
/tekton-otel-instrument --all --namespace fawkes
```
