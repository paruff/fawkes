---
name: trace-propagation-testing
description: "Ensure OpenTelemetry traces propagate across PIPE, OBS, GitOps and the cluster with valid spans and sampling"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating trace_id continuity end to end across the platform
- checking span structure, service boundaries, error spans or sampling rules together
when_not_to_use:
- checking only trace_id propagation between services (use cross-service-trace-continuity)
- checking only parent-child span rules (use span-structure-validation)
- adding OpenTelemetry to a Tekton pipeline (use tekton-otel-instrument)
inputs:
  traces:
    type: string
    description: the OpenTelemetry traces to check
outputs:
  report:
    type: json
    description: trace-report.json with complete and broken chains, plus missing-spans.txt
escalation: If no traces reach the backend at all, report that collection is broken instead of reporting every chain as broken
---

# Skill: Trace Propagation Testing

> **Load trigger:** `"load trace-propagation-testing skill"` > **DORA:** Cap 6 (Operational Visibility)
> **Token cost:** Low

## Purpose

Ensure OpenTelemetry traces propagate across PIPE → OBS → GitOps → cluster.

## Responsibilities

- Validate trace_id continuity
- Validate span structure
- Validate service boundaries
- Validate error spans
- Validate sampling rules

## Inputs

- OpenTelemetry traces

## Outputs

- `trace-report.json`
- `missing-spans.txt`

## Sub-Skills

| Skill                                      | Purpose                                  |
| ------------------------------------------ | ---------------------------------------- |
| `trace-propagation-testing/span-structure-validation` | Validate parent-child relationships |
| `trace-propagation-testing/cross-service-trace-continuity` | Validate cross-service trace propagation |

## Expected Span Chain

```
[PIPE: build] → [OBS: reconcile] → [GitOps: sync] → [Cluster: deploy]
```

## Validation Rules

- [ ] Root span present per trace
- [ ] trace_id consistent across services
- [ ] span_id unique
- [ ] Parent-child relationships valid
- [ ] Error spans have status=ERROR
- [ ] Timing: child start >= parent start

## Tools

- OpenTelemetry Collector
- Jaeger
- Tempo

## Process

1. Run the sub-skills in "Sub-Skills" for continuity and span structure.
2. Check each trace against "Expected Span Chain" and tick "Validation Rules".
3. Report in the "Output Format" and list missing spans in `missing-spans.txt`.

## Output Format

```json
{
  "skill": "trace-propagation-testing",
  "status": "pass | fail",
  "total_traces": 100,
  "complete_traces": 95,
  "broken_chains": 5,
  "missing_spans": [
    {
      "trace_id": "abc123",
      "missing_service": "gitops",
      "missing_operation": "sync"
    }
  ]
}
```

## Success Criteria

- No broken trace chains
- All spans present
