---
name: alert-coverage-testing
description: "Ensure every critical failure mode has an alert with the right severity, threshold, routing and runbook"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating alert rules against the required alerts
- checking alert severity, thresholds or routing
when_not_to_use:
- checking dashboard coverage (use dashboard-coverage-testing)
- linting PromQL syntax and rule style (use promql-rule-audit)
inputs:
  alert_rules:
    type: list[path]
    description: Prometheus alert rule files
outputs:
  report:
    type: json
    description: alert-coverage.json with present, missing and severity counts
escalation: If the rules cannot be parsed, report the parse error and stop instead of counting alerts as missing
---

# Skill: Alert Coverage Testing

> **Load trigger:** `"load alert-coverage-testing skill"` > **DORA:** Cap 6 (Operational Visibility)
> **Token cost:** Low

## Purpose

Ensure all critical failure modes have alerts.

## Responsibilities

- Validate alert rules
- Validate alert severity
- Validate alert routing

## Inputs

- Prometheus alert rules

## Outputs

- `alert-coverage.json`

## Required Alerts

| Alert                  | Severity | Threshold        | Service |
| ---------------------- | -------- | ---------------- | ------- |
| `BuildFailureRateHigh` | critical | > 10% for 5m     | PIPE    |
| `BuildDurationHigh`    | warning  | p95 > 10m for 5m | PIPE    |
| `ReconcileErrorsHigh`  | critical | > 5 for 5m       | OBS     |
| `ReconcileLatencyHigh` | warning  | p95 > 30s for 5m | OBS     |
| `SyncErrorsHigh`       | critical | > 3 for 5m       | GitOps  |
| `PodRestartRateHigh`   | critical | > 3 for 10m      | Cluster |
| `ErrorRateHigh`        | critical | > 5% for 5m      | All     |
| `SLOBudgetExhausted`   | critical | < 10% remaining  | All     |

## Severity Levels

| Level    | Response Time     | Notification      |
| -------- | ----------------- | ----------------- |
| critical | < 15 min          | PagerDuty + Slack |
| warning  | < 1 hour          | Slack             |
| info     | Next business day | Log only          |

## Validation Rules

- [ ] All required alerts defined
- [ ] Severity levels correct
- [ ] Thresholds reasonable
- [ ] Routing configured
- [ ] Runbooks linked

## Process

1. List the alerts defined in the rule files.
2. Compare them with "Required Alerts" and "Severity Levels", then tick "Validation Rules".
3. Report in the "Output Format", naming every missing alert.

## Output Format

```json
{
  "skill": "alert-coverage-testing",
  "status": "pass | fail",
  "total_alerts": 15,
  "required_alerts": 8,
  "present_alerts": 7,
  "missing_alerts": ["SLOBudgetExhausted"],
  "severity_distribution": {
    "critical": 5,
    "warning": 2,
    "info": 0
  },
  "issues": ["SLOBudgetExhausted alert missing"]
}
```

## Success Criteria

- All critical alerts present
- Severity levels appropriate
- Routing configured
