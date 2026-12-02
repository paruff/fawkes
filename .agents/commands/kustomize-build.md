---
description: Build Kustomize overlay and optionally diff against live
agent: fast
---
Build a Kustomize overlay and optionally diff against live cluster.

## Usage

```
/kustomize-build <overlay-path> [--diff] [--namespace <ns>]
```

## Parameters

- `overlay-path` — Path to Kustomize overlay directory (required)
- `--diff` — Diff against live cluster (kubectl diff)
- `--namespace` — Target namespace for diff (default: from overlay)

## Examples

```
/kustomize-build platform/apps/backstage/overlays/prod
/kustomize-build platform/apps/tekton/overlays/dev --diff
/kustomize-build platform/apps/argo-rollouts/overlays/staging --diff --namespace fawkes-staging
```

## Implementation

```bash
#!/bin/bash
set -euo pipefail

OVERLAY_PATH="${1:-}"
DIFF=false
NAMESPACE=""

shift || true
while [[ $# -gt 0 ]]; do
    case $1 in
        --diff)
            DIFF=true
            shift
            ;;
        --namespace)
            NAMESPACE="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

if [[ -z "$OVERLAY_PATH" ]]; then
    echo "Usage: /kustomize-build <overlay-path> [--diff] [--namespace <ns>]"
    exit 1
fi

if [[ ! -d "$OVERLAY_PATH" ]]; then
    echo "Overlay directory not found: $OVERLAY_PATH"
    exit 1
fi

if [[ ! -f "$OVERLAY_PATH/kustomization.yaml" ]]; then
    echo "No kustomization.yaml in $OVERLAY_PATH"
    exit 1
fi

echo "Building $OVERLAY_PATH..."
kustomize build "$OVERLAY_PATH"

if [[ "$DIFF" == "true" ]]; then
    if [[ -z "$NAMESPACE" ]]; then
        # Try to extract namespace from kustomization.yaml
        NAMESPACE=$(grep -E "^namespace:" "$OVERLAY_PATH/kustomization.yaml" | awk '{print $2}' | tr -d '"')
    fi

    if [[ -n "$NAMESPACE" ]]; then
        echo "Diffing against live cluster in namespace $NAMESPACE..."
        kustomize build "$OVERLAY_PATH" | kubectl diff -n "$NAMESPACE" -f -
    else
        echo "Cannot diff: no namespace specified and not found in kustomization.yaml"
        exit 1
    fi
fi
```

## Expected Output

```
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backstage
  namespace: fawkes
...
# If --diff:
diff -u live cluster
```
