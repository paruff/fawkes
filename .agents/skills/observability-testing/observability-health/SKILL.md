---
name: observability-health
description: "Validate that the observability stack is healthy and complete: Prometheus scrapes, Loki ingestion, OTel pipelines, dashboards and alerts"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating Prometheus scrape health or Loki ingestion
- checking that the OTel collector drops no spans
- checking dashboard and alert coverage across the stack
when_not_to_use:
- checking only dashboard coverage (use dashboard-coverage-testing)
- checking only alert coverage (use alert-coverage-testing)
- auditing PromQL rule files (use promql-rule-audit)
inputs:
  stack:
    type: string
    description: the observability stack to check (Prometheus, Loki, Grafana, OTel Collector)
outputs:
  health_report:
    type: json
    description: observability-health.json with per-component status and missing dashboards and alerts
  missing_telemetry:
    type: path
    description: missing-telemetry.txt listing what is not captured
escalation: If a component cannot be queried, mark it unhealthy with the reason instead of skipping it, and report which checks did not run
---

# Skill: Observability System Health & Coverage

> **Load trigger:** `"load observability-health skill"` > **DORA:** Cap 6 (Operational Visibility)
> **Token cost:** Low

## Purpose

Validate that the observability stack itself is healthy, complete, and capturing all required telemetry.

## Responsibilities

- Validate Prometheus scrape health
- Validate Loki ingestion
- Validate OTel collector pipelines
- Validate dashboard coverage
- Validate alert coverage

## Inputs

- Observability stack

## Outputs

- `observability-health.json`
- `missing-telemetry.txt`

## Sub-Skills

| Skill                             | Purpose                     |
| --------------------------------- | --------------------------- |
| `observability-health/dashboard-coverage-testing` | Validate dashboard coverage |
| `observability-health/alert-coverage-testing` | Validate alert coverage |

## Health Checks

| Component      | Check             | Threshold |
| -------------- | ----------------- | --------- |
| Prometheus     | scrape targets up | 100%      |
| Prometheus     | scrape duration   | < 10s     |
| Loki           | ingestion rate    | > 0       |
| Loki           | query latency     | < 5s      |
| OTel Collector | dropped spans     | 0         |
| OTel Collector | export failures   | 0         |

## Validation Rules

- [ ] All scrape targets up
- [ ] Loki ingesting logs
- [ ] OTel collector dropping 0 spans
- [ ] All dashboards present
- [ ] All alerts configured

## Tools

- Prometheus
- Loki
- Grafana
- OTel Collector

## Process

1. Check each component against "Health Checks".
2. Run the sub-skills in "Sub-Skills" for dashboard and alert coverage.
3. Tick "Validation Rules" and report in the "Output Format".

## Output Format

```json
{
  "skill": "observability-health",
  "status": "healthy | degraded | unhealthy",
  "components": {
    "prometheus": { "status": "healthy", "targets_up": 20, "targets_down": 0 },
    "loki": { "status": "healthy", "ingestion_rate": "500/sec" },
    "otel_collector": { "status": "healthy", "dropped_spans": 0 },
    "grafana": { "status": "healthy" }
  },
  "missing_dashboards": [],
  "missing_alerts": []
}
```

## Success Criteria

- All telemetry pipelines healthy
- No missing dashboards or alerts
