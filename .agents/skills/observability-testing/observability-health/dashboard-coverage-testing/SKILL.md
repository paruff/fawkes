---
name: dashboard-coverage-testing
description: "Ensure every critical service has a dashboard with the four golden signal panels and alert panels"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating that each service has a dashboard
- checking golden signal panels and alert panels on dashboards
when_not_to_use:
- checking alert rule coverage (use alert-coverage-testing)
- checking the whole observability stack's health (use observability-health)
inputs:
  dashboards:
    type: list[path]
    description: Grafana dashboard JSON, or the dashboards in a running Grafana
outputs:
  report:
    type: json
    description: dashboard-coverage.json with presence and missing panels per dashboard
escalation: If a dashboard cannot be read, mark it not present with the reason instead of guessing its panels
---

# Skill: Dashboard Coverage Testing

> **Load trigger:** `"load dashboard-coverage-testing skill"` > **DORA:** Cap 6 (Operational Visibility)
> **Token cost:** Low

## Purpose

Ensure all critical services have dashboards with golden signals.

## Responsibilities

- Validate dashboard presence
- Validate golden signal charts
- Validate alert panels

## Inputs

- Grafana dashboards

## Outputs

- `dashboard-coverage.json`

## Required Dashboards

| Dashboard        | Required Panels                                               |
| ---------------- | ------------------------------------------------------------- |
| PIPE Overview    | Build duration, Build success rate, Active builds, Error rate |
| OBS Overview     | Reconcile duration, Queue depth, Reconcile errors             |
| GitOps Overview  | Sync duration, Pending syncs, Sync errors                     |
| Cluster Overview | Pod restarts, Request rate, 5xx rate, CPU/Memory              |
| Release Overview | Release frequency, Lead time, Change failure rate             |

## Panel Requirements

| Golden Signal | Panel Type                  | Metric                              |
| ------------- | --------------------------- | ----------------------------------- |
| Latency       | Time series (p50, p95, p99) | `_duration_seconds`                 |
| Traffic       | Rate                        | `_requests_total`                   |
| Errors        | Rate + Percentage           | `_errors_total` / `_requests_total` |
| Saturation    | Gauge                       | `_utilization_ratio`                |

## Validation Rules

- [ ] Dashboard exists per service
- [ ] All four golden signal panels present
- [ ] Panels use correct metrics
- [ ] Alert panels configured
- [ ] Time range appropriate

## Process

1. List the dashboards and their panels.
2. Compare them with "Required Dashboards" and "Panel Requirements", then tick "Validation Rules".
3. Report in the "Output Format", naming every missing panel.

## Output Format

```json
{
  "skill": "dashboard-coverage-testing",
  "status": "pass | fail",
  "dashboards": {
    "pipe": { "present": true, "panels": 4, "missing": [] },
    "obs": { "present": true, "panels": 4, "missing": [] },
    "gitops": { "present": false, "panels": 0, "missing": ["all"] },
    "cluster": { "present": true, "panels": 3, "missing": ["saturation"] }
  }
}
```

## Success Criteria

- All services have dashboards
- All golden signal panels present
