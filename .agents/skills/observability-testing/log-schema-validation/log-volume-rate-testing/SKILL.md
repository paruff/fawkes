---
name: log-volume-rate-testing
description: "Ensure log volume stays within limits under load by measuring logs per second, bursts and duplicates"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- measuring logs per second during a load test
- detecting log storms or checking sampling rules
when_not_to_use:
- checking required log fields (use log-field-completeness)
- a full log schema review (use log-schema-validation)
inputs:
  logs:
    type: string
    description: logs captured during a load test
outputs:
  report:
    type: json
    description: log-volume.json with rates, bursts and duplicates per service
escalation: If a log storm is filling storage while the test runs, stop the load and report it before finishing the run
---

# Skill: Log Volume & Rate Testing

> **Load trigger:** `"load log-volume-rate-testing skill"` > **DORA:** Cap 6 (Operational Visibility)
> **Token cost:** Low

## Purpose

Ensure log volume remains within acceptable limits under load.

## Responsibilities

- Measure logs/sec under load
- Detect log storms
- Validate sampling rules

## Inputs

- Load test logs

## Outputs

- `log-volume.json`

## Volume Thresholds

| Metric                 | Warning       | Critical      |
| ---------------------- | ------------- | ------------- |
| Logs/sec (per service) | > 1000        | > 5000        |
| Log burst (1s spike)   | > 10x average | > 50x average |
| Log volume (per min)   | > 100KB       | > 1MB         |
| Duplicate logs         | > 5%          | > 20%         |

## Validation Rules

- [ ] Logs/sec within threshold
- [ ] No log storms detected
- [ ] Sampling rules applied correctly
- [ ] No duplicate log entries
- [ ] Log volume stable under load

## Process

1. Measure rates, bursts and duplicates against "Volume Thresholds".
2. Tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "log-volume-rate-testing",
  "status": "pass | warn | fail",
  "metrics": {
    "logs_per_second": 450,
    "peak_burst": 2000,
    "volume_per_minute_kb": 50,
    "duplicates_percent": 0.5,
    "threshold_violations": []
  }
}
```

## Success Criteria

- No log storms
- No excessive log volume
- Volume stable under load
