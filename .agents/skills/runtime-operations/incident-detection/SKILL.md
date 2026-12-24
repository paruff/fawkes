---
name: incident-detection
description: "Watch golden signals, logs and traces for incidents, find anomalies and evaluate alert rules"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- monitoring golden signals for a service or cluster
- deciding whether an incident is happening
- checking for anomalies and triggered alert rules together
when_not_to_use:
- looking only for unusual patterns (use anomaly-detection)
- checking only alert rules (use alert-evaluation)
- an incident that is already confirmed (use incident-triage)
inputs:
  metrics:
    type: string
    description: Prometheus metrics for the services in scope
  logs:
    type: string
    description: Loki logs for the same window
  traces:
    type: string
    description: OTel traces for the same window
outputs:
  report:
    type: json
    description: incident-detection.json, plus anomaly-report.json
escalation: When a critical golden signal is breached, raise an incident before finishing the rest of the checks
---

# Skill: Incident Detection

> **Load trigger:** `"load incident-detection skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Detect operational issues in real time using logs, metrics, traces, and events.

## Responsibilities

- Monitor golden signals (latency, errors, saturation, traffic)
- Detect anomalies
- Detect alert rule triggers
- Detect regression from SLO targets

## Inputs

- Prometheus metrics
- Loki logs
- OTel traces

## Outputs

- `incident-detection.json`
- `anomaly-report.json`

## Sub-Skills

| Skill                                 | Purpose                                    |
| ------------------------------------- | ------------------------------------------ |
| `incident-detection/anomaly-detection` | Detect unusual patterns in telemetry     |
| `incident-detection/alert-evaluation` | Evaluate alert rules and trigger incidents |

## Golden Signals

| Signal     | Metric            | Threshold         |
| ---------- | ----------------- | ----------------- |
| Latency    | p99 response time | > 500ms           |
| Errors     | Error rate        | > 1%              |
| Saturation | CPU/Memory usage  | > 80%             |
| Traffic    | Request rate      | Anomaly detection |

## Detection Rules

- [ ] Golden signals monitored continuously
- [ ] Anomalies detected within 1 minute
- [ ] Alert rules evaluated on schedule
- [ ] Incidents created for triggered alerts

## Process

1. Check each signal against "Golden Signals".
2. Run anomaly-detection and alert-evaluation from "Sub-Skills".
3. Work through "Detection Rules" and report in `incident-detection.json`.

## Tools

- Prometheus for metrics
- Loki for logs
- OTel Collector for traces

## Success Criteria

- Accurate detection of incidents and anomalies
- No false negatives for critical issues
