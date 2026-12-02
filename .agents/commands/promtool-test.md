---
description: Run promtool tests for Prometheus recording/alerting rules
agent: fast
---
Run `promtool test rules` against the DORA test files.

## Usage

```
/promtool-test [--all] [--rules <file>] [--alerts <file>]
```

## Parameters

- `--all` — Run both recording and alert rule tests (default)
- `--rules` — Test recording rules only (tests/prometheus/dora_rules_test.yml)
- `--alerts` — Test alert rules only (tests/prometheus/dora_alerts_test.yml)

## Examples

```
/promtool-test
/promtool-test --rules
/promtool-test --alerts
```

## Implementation

```bash
#!/bin/bash
set -euo pipefail

MODE="${1:-all}"
TEST_DIR="/Users/philruff/projects/github/paruff/fawkes/tests/prometheus"
IMAGE="prom/prometheus@sha256:a75c5a35bc21d7afe69551eefa3cb1e1fb1775fe759408007a66b54ec3de1f29"

run_test() {
    local test_file="$1"
    echo "Running promtool test rules on $test_file..."
    docker run --rm \
        -v "$(pwd):/w" \
        -w "/w/tests/prometheus" \
        --entrypoint promtool \
        "$IMAGE" \
        test rules "$test_file"
}

case "$MODE" in
    --all|all|"")
        run_test "dora_rules_test.yml"
        run_test "dora_alerts_test.yml"
        ;;
    --rules|rules)
        run_test "dora_rules_test.yml"
        ;;
    --alerts|alerts)
        run_test "dora_alerts_test.yml"
        ;;
    *)
        echo "Usage: /promtool-test [--all|--rules|--alerts]"
        exit 1
        ;;
esac
```

## Expected Output

```
  SUCCESS
  SUCCESS
```
