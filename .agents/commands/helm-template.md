---
description: Render Helm chart templates with values
agent: fast
---
Render Helm chart templates for inspection, debugging, or validation.

## Usage

```
/helm-template <chart-path> [--values <values.yaml>] [--namespace <ns>] [--debug]
```

## Parameters

- `chart-path` — Path to Helm chart directory (required)
- `--values` — Values file (can repeat, default: values.yaml)
- `--namespace` — Kubernetes namespace for template (default: default)
- `--debug` — Enable Helm debug output
- `--api-versions` — Kubernetes API versions (default: auto)

## Examples

```
/helm-template platform/apps/backstage/
/helm-template charts/my-app --values values-prod.yaml --namespace production
/helm-template charts/payment-service --debug
```

## Implementation

```bash
#!/bin/bash
set -euo pipefail

CHART_PATH="${1:-}"
shift || true

VALUES_FILES=()
NAMESPACE="default"
DEBUG=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --values)
            VALUES_FILES+=("$2")
            shift 2
            ;;
        --namespace)
            NAMESPACE="$2"
            shift 2
            ;;
        --debug)
            DEBUG=true
            shift
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

if [[ -z "$CHART_PATH" ]]; then
    echo "Usage: /helm-template <chart-path> [--values <file>] [--namespace <ns>] [--debug]"
    exit 1
fi

if [[ ! -d "$CHART_PATH" ]]; then
    echo "Chart directory not found: $CHART_PATH"
    exit 1
fi

HELM_ARGS=("template" "test-release" "$CHART_PATH" "--namespace" "$NAMESPACE")

for vf in "${VALUES_FILES[@]}"; do
    if [[ -f "$vf" ]]; then
        HELM_ARGS+=("--values" "$vf")
    else
        echo "Values file not found: $vf"
        exit 1
    fi
done

if [[ "$DEBUG" == "true" ]]; then
    HELM_ARGS+=("--debug")
fi

helm "${HELM_ARGS[@]}"
```

## Expected Output

Rendered Kubernetes manifests (YAML) to stdout.
