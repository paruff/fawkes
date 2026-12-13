---
name: tekton-otel-instrument
description: "Instrument Tekton Pipelines and Tasks with OpenTelemetry: trace propagation, span attributes and PipelineRun metrics"
when_to_use:
- adding distributed tracing to a Tekton pipeline
- correlating PipelineRun traces with application traces
- measuring pipeline stage durations or queue time
when_not_to_use:
- debugging a failed PipelineRun (use tekton-pipeline-debug)
- instrumenting an application service (use observability)
inputs:
  pipeline:
    type: string
    description: Pipeline name, matching ^[a-z0-9]([-a-z0-9]*[a-z0-9])?$
  namespace:
    type: string
    description: Namespace of the pipeline
  collector_endpoint:
    type: string
    description: OTLP endpoint of the collector
outputs:
  instrumented_resources:
    type: yaml
    description: Patched Pipeline and Tasks plus the collector ConfigMap
escalation: If a name or namespace is not a valid DNS label, stop and report instead of generating YAML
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
5. **Log Correlation** — Inject trace ID into structured logs
6. **Sampling Control** — Head/tail sampling via OTEL Collector config

## MCP Tools Used

- `kubernetes` (mcp-server-kubernetes): Patch Task/Pipeline specs
- `tekton-mcp-server`: Get Pipeline/Task definitions
- `opentelemetry` (if available): Collector config

## Templates

Validated by `tests/unit/test_skill_templates.py` and the `check-yaml`/`yamllint` hooks. Copy from these, do not retype them:

- [`templates/tekton-otel/collector-config.yaml`](../../../templates/tekton-otel/collector-config.yaml) — collector ConfigMap (OTLP receiver, tail sampling, Tempo exporter)
- [`templates/tekton-otel/snippets.yaml`](../../../templates/tekton-otel/snippets.yaml) — PipelineRun trace labels, Task sidecar, step wrapper, trace-propagation results, `init-trace` task

## Prompt Template

```
You are a Tekton OpenTelemetry instrumentation expert. Instrument:

- Pipeline: <pipeline-name> (namespace: <ns>) — names and namespace must match `^[a-z0-9]([-a-z0-9]*[a-z0-9])?$`; if not, stop and report instead of generating YAML
- Tasks: <task1>, <task2>, ...
- OTEL Collector: <endpoint> (e.g., http://otel-collector:4317)

Apply, in order: PipelineRun labels, collector sidecar per Task, step wrapper, trace Results,
`init-trace` first task, collector ConfigMap — all from the template files above.
Optional (`--webhook`): a MutatingWebhookConfiguration (needs cert-manager certs) that adds the
sidecar, `TEKTON_TRACEPARENT`/`TEKTON_TRACESTATE` env vars and the otel config volume to every TaskRun Pod.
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
PipelineRun → init-trace (root span) → Task A (child span, traceparent via Result)
  → Step spans; Task B receives traceparent from Task A's Result

### Files Generated
- the patched Pipeline/Task manifests (sidecar, step wrapper, results from `templates/tekton-otel/snippets.yaml`)
- the collector ConfigMap from `templates/tekton-otel/collector-config.yaml`
- optional webhook manifest (no template exists; write it from the description above)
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

Spans in Tempo/Grafana: `{service.name="tekton-pipeline"}`. Metrics in Prometheus:
`rate(tekton_taskrun_duration_seconds_sum[5m])`.

## Process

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
