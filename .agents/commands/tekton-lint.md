---
description: Lint Tekton Pipeline/Task YAML files
agent: fast
---
Lint Tekton Pipeline, Task, PipelineRun, and TaskRun YAML files for syntax and best practices.

## Usage

```
/tekton-lint <path> [--strict]
```

## Parameters

- `path` — File or directory to lint (required)
- `--strict` — Enable strict mode (fail on warnings)

## Examples

```
/tekton-lint platform/apps/tekton/
/tekton-lint platform/apps/tekton/golden-path-pipeline.yaml --strict
/tekton-lint .tekton/
```

## Implementation

```bash
#!/bin/bash
set -euo pipefail

TARGET="${1:-}"
STRICT=false

if [[ "${2:-}" == "--strict" ]]; then
    STRICT=true
fi

if [[ -z "$TARGET" ]]; then
    echo "Usage: /tekton-lint <path> [--strict]"
    exit 1
fi

if [[ ! -e "$TARGET" ]]; then
    echo "Path not found: $TARGET"
    exit 1
fi

# Find all Tekton YAML files
FILES=()
if [[ -f "$TARGET" ]]; then
    FILES+=("$TARGET")
else
    while IFS= read -r -d '' file; do
        FILES+=("$file")
    done < <(find "$TARGET" -type f \( -name "*.yaml" -o -name "*.yml" \) -print0)
fi

if [[ ${#FILES[@]} -eq 0 ]]; then
    echo "No YAML files found in $TARGET"
    exit 0
fi

# Validate each file with kubectl dry-run (validates CRD schema)
FAILED=0
for file in "${FILES[@]}"; do
    echo "Linting $file..."

    # Check if it's a Tekton resource
    if grep -q "tekton.dev/v1" "$file" 2>/dev/null; then
        # Validate with kubectl (requires cluster with Tekton CRDs)
        if kubectl apply --dry-run=client -f "$file" >/dev/null 2>&1; then
            echo "  ✓ Schema valid"
        else
            echo "  ✗ Schema validation failed"
            kubectl apply --dry-run=client -f "$file"
            FAILED=1
        fi

        # Additional checks
        # 1. Required labels
        if ! grep -q "app.kubernetes.io/managed-by" "$file"; then
            echo "  ⚠ Missing app.kubernetes.io/managed-by label"
            [[ "$STRICT" == "true" ]] && FAILED=1
        fi

        # 2. PipelineRun has pipelineRef or pipelineSpec
        if grep -q "kind: PipelineRun" "$file"; then
            if ! grep -q "pipelineRef:\|pipelineSpec:" "$file"; then
                echo "  ✗ PipelineRun missing pipelineRef or pipelineSpec"
                FAILED=1
            fi
        fi

        # 3. TaskRun has taskRef or taskSpec
        if grep -q "kind: TaskRun" "$file"; then
            if ! grep -q "taskRef:\|taskSpec:" "$file"; then
                echo "  ✗ TaskRun missing taskRef or taskSpec"
                FAILED=1
            fi
        fi

        # 4. Resources have resource limits
        if grep -q "kind: Task" "$file" && ! grep -q "resources:" "$file"; then
            echo "  ⚠ Task missing resource limits (cpu/memory)"
            [[ "$STRICT" == "true" ]] && FAILED=1
        fi
    fi
done

if [[ $FAILED -eq 1 ]]; then
    echo "Lint failed"
    exit 1
else
    echo "All files passed lint"
    exit 0
fi
```

## Expected Output

```
Linting platform/apps/tekton/golden-path-pipeline.yaml...
  ✓ Schema valid
  ✓ PipelineRun has pipelineRef
All files passed lint
```
