---
name: reusable-workflow-builder
description: "Create or change GitHub reusable workflows and their callers, with typed inputs, declared outputs and passed secrets"
license: MIT
compatibility: opencode
when_to_use:
- creating a reusable workflow under .github/workflows/
- changing a reusable-*.yml file or one of its callers
when_not_to_use:
- auditing a workflow for security issues (use workflow-security-audit)
- debugging a Tekton pipeline run (use tekton-pipeline-debug)
inputs:
  workflow:
    type: path
    description: the reusable-*.yml file to create or change
  callers:
    type: list[path]
    description: caller workflows that use it
outputs:
  reusable_workflow:
    type: yaml
    description: workflow_call workflow following the template and rules
  caller_changes:
    type: diff
    description: matching with and secrets blocks in each caller
escalation: If a caller's with or secrets block does not match the reusable workflow's inputs, stop and report the mismatch instead of guessing which side is right
---

# Reusable Workflow Builder — Fawkes

## File locations

- Reusable workflows: `.github/workflows/reusable-*.yml`
- Caller workflows: `.github/workflows/*.yml` (not prefixed `reusable-`)
- Composite actions: `.github/actions/*/action.yml`

## Reusable workflow template

```yaml
name: Reusable <Name>

"on":
  workflow_call:
    inputs:
      input-name:
        description: "Description"
        required: true
        type: string
    secrets:
      secret-name:
        required: true
    outputs:
      output-name:
        description: "Description"
        value: ${{ jobs.job-name.outputs.output-name }}

permissions:
  contents: read

jobs:
  job-name:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
    outputs:
      output-name: ${{ steps.step-id.outputs.value }}
    steps:
      - uses: actions/checkout@SHA
      - id: step-id
        run: echo "value=..." >> "$GITHUB_OUTPUT"
      - if: always()
        run: echo "job-finish:$(date -u +%Y-%m-%dT%H:%M:%SZ)"
```

## Caller template

```yaml
jobs:
  caller-job:
    uses: ./.github/workflows/reusable-<name>.yml
    with:
      input-name: "value"
    secrets:
      secret-name: ${{ secrets.SECRET_NAME }}
```

## Rules

1. **Never hardcode secrets** — pass via `secrets:` block
2. **Always `timeout-minutes`** on every job in reusable AND caller
3. **`permissions:` minimal** — both in reusable and caller
4. **DORA timestamps** in reusable workflow jobs too
5. **`outputs:` declared** at both job and workflow level
6. **`inputs:` typed** — use `string`, `boolean`, `number` — never untyped
7. **Caller must reference path** — `./.github/workflows/reusable-*.yml` (not `owner/repo/.github/...`)

## Process

1. Start from "Reusable workflow template" and "Caller template", using the paths in "File locations".
2. Apply every item under "Rules" to both the reusable workflow and its callers.
3. Run the commands under "Validate" and check against "Common mistakes".

## Common mistakes

- Reusable workflow declares `inputs` but caller uses `with:` — these must match exactly
- Missing `secrets: inherit` when caller passes all secrets
- Forgetting `if: always()` on DORA finish timestamp
- Step `id:` missing on output-producing steps

## Validate

```bash
# Check reusable workflow has correct trigger
grep -A5 "workflow_call:" .github/workflows/reusable-*.yml

# Check caller uses correct path
grep "uses: ./.github/workflows/reusable-" .github/workflows/*.yml

# Check all jobs have timeout
grep -B5 "runs-on:" .github/workflows/reusable-*.yml | grep -v "timeout-minutes"
```
