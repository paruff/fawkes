---
description: Diff ArgoCD Application live state vs Git
agent: medium
---
Diff an ArgoCD Application's live cluster state against the Git manifest.

## Usage

```
/argocd-diff <app-name> [--namespace <ns>] [--grpc-web]
```

## Parameters

- `app-name` — ArgoCD Application name (required)
- `--namespace` — ArgoCD namespace (default: fawkes)
- `--grpc-web` — Use grpc-web for ArgoCD API (default: true)

## Examples

```
/argocd-diff my-app
/argocd-diff payment-api --namespace argocd
/argocd-diff --all --namespace fawkes
```

## Implementation

```bash
#!/bin/bash
set -euo pipefail

APP_NAME="${1:-}"
NAMESPACE="${2:-fawkes}"

if [[ -z "$APP_NAME" ]]; then
    echo "Usage: /argocd-diff <app-name> [--namespace <ns>]"
    exit 1
fi

# Use argocd CLI if available, otherwise use argocd-mcp
if command -v argocd >/dev/null 2>&1; then
    argocd app diff "$APP_NAME" --grpc-web
else
    # Use argocd-mcp via OpenCode's MCP
    # The agent will call the MCP tool
    echo "Using argocd-mcp to diff $APP_NAME in namespace $NAMESPACE"
fi
```

## Expected Output

```diff
- live cluster
+ git manifest
```
