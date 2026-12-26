---
name: incident-correlation
description: "Correlate alerts, anomalies, logs, metrics, traces and service dependencies into a single incident"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- several alerts or anomalies fire together and may be one incident
- unifying telemetry and dependency information into one incident record
when_not_to_use:
- grouping telemetry by trace ID, error pattern or time only (use signal-correlation)
- tracing a failure along the dependency graph only (use dependency-correlation)
- deciding how severe the incident is (use severity-classification)
inputs:
  telemetry:
    type: string
    description: logs, metrics and traces, plus the service dependency graph
outputs:
  incident:
    type: json
    description: correlated-incident.json with the signals, the correlation method, the root cause service and the affected services
escalation: When signals are linked only by time or a similar pattern, report the correlation as candidate or possible, as "Correlation Rules" grades it, rather than as definite
---

# Skill: Incident Correlation

> **Load trigger:** `"load incident-correlation skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Correlate multiple signals (logs, metrics, traces, events) into a single incident.

## Responsibilities

- Correlate alerts
- Correlate anomalies
- Correlate service dependencies
- Produce unified incident

## Inputs

- Telemetry data (logs, metrics, traces)
- Dependency graph

## Outputs

- `correlated-incident.json`

## Sub-Skills

| Skill                                         | Purpose                              |
| --------------------------------------------- | ------------------------------------ |
| `incident-correlation/signal-correlation`     | Correlate logs, metrics, traces      |
| `incident-correlation/dependency-correlation` | Use dependency graph for correlation |

## Correlation Methods

### Time-Based

- Events within a time window (e.g., 5 minutes) are candidates
- Shorter windows = higher confidence
- Longer windows = broader correlation

### Trace-Based

- Events sharing a trace_id are correlated
- Parent-child span relationships link services

### Dependency-Based

- Upstream failure causing downstream symptoms
- Shared root cause across dependent services

### Pattern-Based

- Similar error messages across services
- Similar metric anomalies across services

## Correlation Rules

- [ ] Events within 5 minutes are candidates
- [ ] Shared trace_id = definite correlation
- [ ] Dependency path = probable correlation
- [ ] Similar pattern = possible correlation

## Process

1. Run signal-correlation and dependency-correlation from "Sub-Skills".
2. Apply the "Correlation Methods" and grade each link with "Correlation Rules".
3. Report the unified incident in the "Output Format".

## Output Format

```json
{
  "skill": "incident-correlation",
  "incident_id": "INC-123",
  "signals": [
    { "type": "alert", "source": "prometheus", "message": "High error rate" },
    { "type": "log", "source": "loki", "message": "Connection timeout" },
    { "type": "trace", "source": "tempo", "trace_id": "abc123" }
  ],
  "correlation_method": "trace-based",
  "root_cause_service": "payment-api",
  "affected_services": ["checkout", "order-service"]
}
```

## Success Criteria

- Accurate incident correlation
- Root cause identified
- Affected services listed
