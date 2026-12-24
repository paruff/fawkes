---
name: root-cause-hypothesis
description: "Suggest the likely root cause of an incident from its logs, metrics and traces"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- analysing logs, metrics and traces to find a probable root cause
when_not_to_use:
- assigning severity (use severity-classification)
- a full incident triage (use incident-triage)
inputs:
  telemetry:
    type: string
    description: the logs, metrics and traces around the incident
outputs:
  report:
    type: json
    description: root-cause.json with the hypothesis and the evidence for it
escalation: Mark the hypothesis as unconfirmed until someone has checked it, and list the evidence that would confirm or rule it out
---

# Skill: Root Cause Hypothesis

> **Load trigger:** `"load root-cause-hypothesis skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Generate a likely root cause hypothesis based on telemetry.

## Responsibilities

- Analyze logs for error patterns
- Analyze metrics for anomalies
- Analyze traces for latency/errors
- Identify probable root cause

## Inputs

- Telemetry data (logs, metrics, traces)

## Outputs

- `root-cause.json`

## Analysis Methods

### Log Analysis

- [ ] Identify error messages
- [ ] Identify error frequency
- [ ] Identify error correlation with time
- [ ] Identify affected components

### Metric Analysis

- [ ] Identify anomalous metrics
- [ ] Identify metric correlations
- [ ] Identify timing of anomalies
- [ ] Identify affected services

### Trace Analysis

- [ ] Identify slow spans
- [ ] Identify error spans
- [ ] Identify dependency failures
- [ ] Identify bottleneck services

## Common Root Causes

| Symptom                 | Likely Root Cause                        |
| ----------------------- | ---------------------------------------- |
| Connection timeout      | Network issue or downstream service down |
| OOMKilled               | Memory leak or insufficient limits       |
| 500 errors after deploy | Bad deployment, rollback                 |
| Slow responses          | Resource contention, database query      |
| Disk full               | Log accumulation, data growth            |

## Process

1. Work through each checklist in "Analysis Methods".
2. Match the symptoms against "Common Root Causes".
3. Report the hypothesis and its evidence in the "Output Format".

## Output Format

```json
{
  "skill": "root-cause-hypothesis",
  "incident_id": "INC-123",
  "hypotheses": [
    {
      "rank": 1,
      "root_cause": "Database connection pool exhausted",
      "confidence": "HIGH",
      "evidence": [
        "Error log: 'connection pool exhausted'",
        "Metric: db_connections_used at 100%",
        "Trace: db span shows timeout"
      ]
    }
  ]
}
```

## Success Criteria

- Useful root cause hypothesis
- Evidence provided for each hypothesis
- Confidence level assigned
