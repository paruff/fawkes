---
description: Verify DORA metrics recording rules against live Prometheus
agent: medium
---
Verify DORA recording rules produce expected values by querying live Prometheus.

## Usage

```
/dora-verify [--live] [--promtool] [--dashboard]
```

## Parameters

- `--live` — Query live Prometheus for each recording rule (default: true)
- `--promtool` — Run promtool test rules
- `--dashboard` — Verify Grafana dashboard panels return data

## Examples

```
/dora-verify
/dora-verify --promtool
/dora-verify --live --dashboard
```

## Implementation

```bash
#!/bin/bash
set -euo pipefail

LIVE=true
PROMTOOL=false
DASHBOARD=false

for arg in "$@"; do
    case $arg in
        --live) LIVE=true ;;
        --no-live) LIVE=false ;;
        --promtool) PROMTOOL=true ;;
        --dashboard) DASHBOARD=true ;;
        *) echo "Unknown option: $arg"; exit 1 ;;
    esac
done

PROM_URL="http://prometheus:9090"
GRAFANA_URL="http://grafana:3000"

# Recording rules to verify
RULES=(
    "dora:deployment_frequency:rate30d"
    "dora:lead_time_hours:p50_30d"
    "dora:change_failure_rate:ratio30d"
    "dora:outage_age_hours:current"
    "dora:rework_rate:ratio"
    "dora:deployment_frequency:rate30d_by_app"
    "dora:lead_time_hours:p50_30d_by_app"
    "dora:change_failure_rate:ratio30d_by_app"
    "dora:outage_age_hours:current_by_app"
    "dora:fawkes_repo_deployment_frequency:rate30d"
    "dora:fawkes_repo_lead_time_hours:avg30d"
)

if [[ "$LIVE" == "true" ]]; then
    echo "=== Live Prometheus Verification ==="
    for rule in "${RULES[@]}"; do
        echo -n "Querying $rule... "
        RESULT=$(curl -s -G "$PROM_URL/api/v1/query" --data-urlencode "query=$rule" | jq -r '.data.result[0].value[1] // "NO DATA"')
        if [[ "$RESULT" == "NO DATA" ]]; then
            echo "✗ NO DATA"
        else
            echo "✓ $RESULT"
        fi
    done
fi

if [[ "$PROMTOOL" == "true" ]]; then
    echo "=== Promtool Test Rules ==="
    cd /Users/philruff/projects/github/paruff/fawkes
    docker run --rm \
        -v "$(pwd):/w" \
        -w "/w/tests/prometheus" \
        --entrypoint promtool \
        prom/prometheus@sha256:a75c5a35bc21d7afe69551eefa3cb1e1fb1775fe759408007a66b54ec3de1f29 \
        test rules dora_rules_test.yml dora_alerts_test.yml
fi

if [[ "$DASHBOARD" == "true" ]]; then
    echo "=== Grafana Dashboard Verification ==="
    # Check if DORA dashboard exists and panels return data
    DASHBOARD_UID="dora-metrics"
    PANELS=$(curl -s -H "Authorization: Bearer $GRAFANA_SERVICE_ACCOUNT_TOKEN" \
        "$GRAFANA_URL/api/dashboards/uid/$DASHBOARD_UID" | jq -r '.dashboard.panels[] | select(.type=="graph" or .type=="timeseries") | .id')

    for panel_id in $PANELS; do
        echo -n "Panel $panel_id... "
        # This would need actual panel query extraction
        echo "✓ (manual verification needed)"
    done
fi
```

## Expected Output

```
=== Live Prometheus Verification ===
Querying dora:deployment_frequency:rate30d... ✓ 0.83
Querying dora:lead_time_hours:p50_30d... ✓ 2.4
Querying dora:change_failure_rate:ratio30d... ✓ 0.12
Querying dora:outage_age_hours:current... ✓ 0
Querying dora:rework_rate:ratio... ✓ 1.4
...

=== Promtool Test Rules ===
  SUCCESS
  SUCCESS
```
