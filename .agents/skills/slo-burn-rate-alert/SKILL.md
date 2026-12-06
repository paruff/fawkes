---
name: slo-burn-rate-alert
description: "Generate multi-window, multi-burn-rate SLO alert rules for Prometheus and Grafana from SLO definitions"
---

# Skill: slo-burn-rate-alert

## Purpose

Generate SLO-based burn rate alerts (Google SRE workbook style) for Prometheus/Grafana. Creates multi-window, multi-burn-rate alerting rules from SLO definitions.

## When to Use

- Defining SLOs for new services
- Converting error budgets to alert rules
- Tuning alert sensitivity (avoid fatigue, catch real incidents)
- Migrating from static thresholds to SLO-based alerts

## Capabilities

1. **SLO Definition Parsing** — Service, SLI (latency/availability), target, window
2. **Burn Rate Calculation** — Fast (1h/5m), Medium (6h/15m), Slow (3d/1h) windows
3. **Alert Rule Generation** — PrometheusRule YAML with `for:`, labels, annotations
4. **Error Budget Policy** — Page on 2% budget burn in 1h, ticket on 10% in 6h
5. **Grafana Dashboard** — Burn rate visualization, error budget remaining

## MCP Tools Used

- `prometheus-mcp`: Query SLI metrics, test rule expressions
- `grafana` (mcp-grafana): Create/update dashboard

## Prompt Template

```
You are an SLO burn-rate alert generator. Create alerts for:

### SLO Definition
```yaml
service: "payment-api"
sli:
  type: "latency"  # or "availability"
  metric: "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{job=\"payment-api\"}[5m]))"
  threshold: "0.5"  # 500ms
  target: 0.999     # 99.9% requests < 500ms
windows:
  - "1h"   # fast burn
  - "6h"   # medium burn
  - "3d"   # slow burn
errorBudgetPolicy:
  - alert: "page"
    burnRate: 14.4  # 2% budget in 1h = 14.4x normal burn
    window: "1h"
  - alert: "ticket"
    burnRate: 6     # 10% budget in 6h = 6x normal burn
    window: "6h"
```

### Burn Rate Math

| Window | Target | Budget | 1% Budget | 2% Budget | 5% Budget | 10% Budget |
|--------|--------|--------|-----------|-----------|-----------|------------|
| 1h     | 99.9%  | 36s    | 0.36s     | 0.72s     | 1.8s      | 3.6s       |
| 6h     | 99.9%  | 216s   | 2.16s     | 4.32s     | 10.8s     | 21.6s      |
| 3d     | 99.9%  | 2592s  | 25.9s     | 51.8s     | 129.6s    | 259.2s     |

Burn Rate = (Error Rate / (1 - Target)) / Window Hours
- 2% budget in 1h → 14.4x normal burn rate
- 10% budget in 6h → 6x normal burn rate

### Generated Alert Rules (PrometheusRule)

```yaml
groups:
- name: payment-api-slo-burn-rate
  rules:
  # Fast burn (page) - 2% budget in 1h
  - alert: PaymentAPIHighBurnRate1h
    expr: |
      (
        sum(rate(http_requests_total{job="payment-api",status=~"5.."}[5m]))
        /
        sum(rate(http_requests_total{job="payment-api"}[5m]))
      ) > (1 - 0.999) * 14.4
    for: 2m
    labels:
      severity: critical
      slo: payment-api
      burn_rate: "14.4x"
      window: "1h"
    annotations:
      summary: "Payment API burning 2% error budget in 1h (14.4x)"
      runbook: "https://runbooks.example.com/payment-api-high-burn-rate"

  # Medium burn (ticket) - 10% budget in 6h
  - alert: PaymentAPIHighBurnRate6h
    expr: |
      (
        sum(rate(http_requests_total{job="payment-api",status=~"5.."}[15m]))
        /
        sum(rate(http_requests_total{job="payment-api"}[15m]))
      ) > (1 - 0.999) * 6
    for: 15m
    labels:
      severity: warning
      slo: payment-api
      burn_rate: "6x"
      window: "6h"
    annotations:
      summary: "Payment API burning 10% error budget in 6h (6x)"

  # Slow burn (info) - 10% budget in 3d
  - alert: PaymentAPIHighBurnRate3d
    expr: |
      (
        sum(rate(http_requests_total{job="payment-api",status=~"5.."}[1h]))
        /
        sum(rate(http_requests_total{job="payment-api"}[1h]))
      ) > (1 - 0.999) * 1
    for: 1h
    labels:
      severity: info
      slo: payment-api
      burn_rate: "1x"
      window: "3d"
    annotations:
      summary: "Payment API burning error budget faster than expected (3d window)"
```

### Multi-Window Implementation (Google SRE Style)

For each alert, use multiple sub-expressions with different windows:
```promql
# Page alert: 2% budget in 1h OR 5% budget in 6h
(
  # 1h window, 2% budget
  (error_rate_5m / (1-target)) > 14.4
  AND
  (error_rate_5m / (1-target)) > 14.4 * 0.5  # 5m sub-window
)
OR
(
  # 6h window, 5% budget
  (error_rate_15m / (1-target)) > 6
  AND
  (error_rate_15m / (1-target)) > 6 * 0.25  # 15m sub-window
)
```

### Grafana Dashboard

- Error budget remaining (%), time to exhaustion
- Burn rate multiplier over time (1h, 6h, 3d)
- Active alerts table with burn rate
- SLI trend vs target

### Output Format

```
## SLO Burn Rate Alerts: payment-api

### SLO Definition
- SLI: latency (p95 < 500ms)
- Target: 99.9%
- Windows: 1h, 6h, 3d

### Generated PrometheusRule
- payment-api-slo-burn-rate.yaml (3 alert rules)

### Alert Summary
| Alert | Severity | Window | Burn Rate | Budget % | For |
|-------|----------|--------|-----------|----------|-----|
| PaymentAPIHighBurnRate1h | critical | 1h | 14.4x | 2% | 2m |
| PaymentAPIHighBurnRate6h | warning | 6h | 6x | 10% | 15m |
| PaymentAPIHighBurnRate3d | info | 3d | 1x | 10% | 1h |

### Files
- platform/apps/prometheus/rules/slo-payment-api.yaml
- platform/apps/grafana/dashboards/slo-payment-api.json
```

## Workflow

1. Collect SLO definition (service, SLI, target, windows)
2. Calculate burn rate thresholds for each window
3. Generate PrometheusRule with multi-window alerts
4. Generate Grafana dashboard JSON
5. Test expressions with `prometheus-mcp` against live data
6. Write files to `platform/apps/prometheus/rules/` and `platform/apps/grafana/dashboards/`

## Example Usage

```
/slo-burn-rate-alert --service payment-api --sli latency --target 0.999 --threshold 0.5
/slo-burn-rate-alert --file slo-payment-api.yaml
/slo-burn-rate-alert --interactive
```
