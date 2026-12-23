---
name: metrics-validation
description: "Ensure Fawkes components expose correct metrics: names, cardinality, histogram buckets, freshness and golden signals"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating Prometheus metric names against the naming convention
- checking metric cardinality, histogram buckets or freshness
- checking that golden signals are present
when_not_to_use:
- checking only the four golden signals per service (use golden-signal-validation)
- checking only label cardinality (use metric-cardinality-testing)
- auditing PromQL rule files (use promql-rule-audit)
inputs:
  scrape_data:
    type: string
    description: the Prometheus scrape data to check
outputs:
  report:
    type: json
    description: metrics-report.json with name, cardinality and golden-signal results
escalation: If Prometheus cannot be queried, report which checks did not run instead of passing them
---

# Skill: Metrics Validation

> **Load trigger:** `"load metrics-validation skill"` > **DORA:** Cap 6 (Operational Visibility)
> **Token cost:** Low

## Purpose

Ensure all Fawkes components expose correct, meaningful, and standards-compliant metrics.

## Responsibilities

- Validate Prometheus metric names
- Validate cardinality
- Validate histogram buckets
- Validate metric freshness
- Validate golden signals (latency, errors, saturation, traffic)

## Inputs

- Prometheus scrape data

## Outputs

- `metrics-report.json`

## Sub-Skills

| Skill                               | Purpose                         |
| ----------------------------------- | ------------------------------- |
| `metrics-validation/golden-signal-validation` | Validate four golden signals |
| `metrics-validation/metric-cardinality-testing` | Detect high-cardinality metrics |

## Metric Naming Convention

| Pattern                                 | Example                               |
| --------------------------------------- | ------------------------------------- |
| `<namespace>_<subsystem>_<name>_<unit>` | `fawkes_pipe_build_duration_seconds`  |
| Counter: `_total` suffix                | `fawkes_pipe_builds_total`            |
| Histogram: `_bucket`, `_sum`, `_count`  | `fawkes_pipe_duration_seconds_bucket` |
| Gauge: no suffix                        | `fawkes_pipe_active_builds`           |

## Validation Rules

- [ ] Metric names follow convention
- [ ] No high-cardinality labels
- [ ] Histogram buckets reasonable
- [ ] Metrics fresh (< 60s stale)
- [ ] Golden signals present

## Tools

- Prometheus
- promtool

## Process

1. Check metric names against "Metric Naming Convention".
2. Run the sub-skills in "Sub-Skills" for golden signals and cardinality.
3. Tick "Validation Rules" and report in the "Output Format".

## Output Format

```json
{
  "skill": "metrics-validation",
  "status": "pass | fail",
  "total_metrics": 150,
  "valid_names": 148,
  "invalid_names": 2,
  "high_cardinality": 1,
  "golden_signals": "complete",
  "issues": []
}
```

## Success Criteria

- No invalid metrics
- No high-cardinality labels
- Golden signals complete
