---
name: github-actions
description: 'Use when editing GitHub Actions workflows: pin actions to SHAs, set timeout-minutes, minimal permissions, DORA timestamps'
license: MIT
compatibility: opencode
when_to_use:
- creating or editing a file under .github/workflows
- adding a job or step to a workflow
when_not_to_use:
- auditing workflow security risks (use workflow-security-audit)
- creating a reusable workflow (use reusable-workflow-builder)
inputs:
  workflow_file:
    type: path
    description: workflow YAML being created or edited
outputs:
  workflow_file:
    type: path
    description: workflow meeting the five rules, with DORA job timestamps
escalation: If an action has no known commit SHA, leave a visible TODO and report it rather than pinning to a tag or inventing a SHA
---

# GitHub Actions — Fawkes

## Process

Apply these rules:

1. Pin actions to SHA: `uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683`
2. `timeout-minutes` on every job
3. `${{ secrets.NAME }}` only — never hardcoded secrets
4. Minimal `permissions` per job
5. `paths-ignore` for docs-only PRs

Template:

```yaml
jobs:
  job-name:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@SHA
```

DORA timestamps:

```yaml
- run: echo "job-start:$(date -u +%Y-%m-%dT%H:%M:%SZ)"
- if: always() run: echo "job-finish:$(date -u +%Y-%m-%dT%H:%M:%SZ)"
```

Validate:

```bash
python -c "import yaml; yaml.safe_load(open('FILE'))"
grep "uses:" FILE | grep -v "@[a-f0-9]\{40\}"  # find unpinned
```
