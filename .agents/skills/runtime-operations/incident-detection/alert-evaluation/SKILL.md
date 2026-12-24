---
name: alert-evaluation
description: "Evaluate Prometheus alert rules, check their severity and routing, and decide whether to open an incident"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- checking whether a firing alert should open an incident
- validating an alert's severity or routing
when_not_to_use:
- looking for unusual patterns with no alert rule (use anomaly-detection)
- a full detection pass over all golden signals (use incident-detection)
inputs:
  rules:
    type: string
    description: the PrometheusRule resources in scope
  metrics:
    type: string
    description: the metrics those rules read
outputs:
  report:
    type: json
    description: alert-evaluation.json with each alert's verdict, severity and route
escalation: When a critical alert has no route or escalation policy, say so in the report and open the incident anyway
---

# Skill: Alert Rule Evaluation

> **Load trigger:** `"load alert-evaluation skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Evaluate alert rules and determine if an incident should be triggered.

## Responsibilities

- Evaluate Prometheus alert rules
- Validate severity
- Validate alert routing
- Trigger incident creation

## Inputs

- Alert rules (PrometheusRule resources)
- Metrics

## Outputs

- `alert-evaluation.json`

## Evaluation Rules

### Alert Validity

- [ ] Alert rule exists and is active
- [ ] Alert condition is met
- [ ] Alert duration threshold met (no flapping)
- [ ] Alert severity is appropriate

### Severity Validation

| Alert Severity | Incident Severity | Response          |
| -------------- | ----------------- | ----------------- |
| critical       | SEV1/SEV2         | Immediate         |
| warning        | SEV3/SEV4         | Within 1 hour     |
| info           | SEV5              | Next business day |

### Routing

- [ ] Alert routed to correct team
- [ ] Alert routed to correct channel
- [ ] Escalation policy followed

## Process

1. Check each alert against "Alert Validity".
2. Map its severity with "Severity Validation" and check "Routing".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "alert-evaluation",
  "alerts_evaluated": 5,
  "alerts_triggered": [
    {
      "alert_name": "HighErrorRate",
      "severity": "critical",
      "condition": "error_rate > 0.05 for 5m",
      "current_value": 0.08,
      "incident_created": true,
      "incident_id": "INC-123"
    }
  ]
}
```

## Success Criteria

- Correct alert evaluation
- Incidents created for triggered alerts
- Severity validated
