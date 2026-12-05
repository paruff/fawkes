---
name: template-drift-detection
description: "Detect when a project drifts from the uFawkesAI template or golden paths. Use when comparing repos to templates, detecting modified files, or identifying outdated workflows."
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
---

# Skill: Template Drift Detection

> **Load trigger:** `"load template-drift-detection skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

## Purpose

Detect when a project drifts from the uFawkesAI template or golden paths.

## Responsibilities

- Compare project repo to template
- Detect missing or modified files
- Detect outdated workflows
- Detect outdated pipeline-spec.yaml

## Inputs

- Project repo
- Template repo

## Outputs

- `drift-report.json`
- `drift-diff.txt`

## Drift Categories

| Category          | Description              | Severity |
| ----------------- | ------------------------ | -------- |
| Missing file      | Required file deleted    | High     |
| Modified file     | Template file changed    | Medium   |
| Outdated workflow | Workflow behind template | Medium   |
| Extra file        | Non-template file added  | Low      |
| Schema drift      | pipeline-spec changed    | High     |

## Validation Rules

- [ ] All template files present
- [ ] No unapproved modifications
- [ ] Workflows up to date
- [ ] pipeline-spec.yaml current
- [ ] Drift severity assessed

## Output Format

```json
{
  "skill": "template-drift-detection",
  "status": "clean | drift_detected",
  "drift": {
    "missing": [],
    "modified": ["Dockerfile"],
    "outdated": [".github/workflows/ci.yml"],
    "extra": []
  },
  "severity": "medium"
}
```

## Success Criteria

- Accurate drift detection
- Clear severity assessment

## Sub-skill: Pipeline Spec Drift Detection

> **Load trigger:** `"load pipeline-spec-drift-detection skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

### Purpose

Detect drift in pipeline-spec.yaml.

### Responsibilities

- Compare pipeline-spec.yaml to golden version
- Detect missing stages
- Detect modified contracts
- Detect schema changes

### Inputs

- `pipeline-spec.yaml`
- Golden pipeline-spec.yaml

### Outputs

- `pipeline-spec-drift.json`

### Drift Checks

| Check             | Description                  |
| ----------------- | ---------------------------- |
| Missing stage     | Required stage removed       |
| Modified contract | Stage inputs/outputs changed |
| Schema change     | Spec structure changed       |
| Version drift     | Spec version outdated        |
| Extra stage       | Non-standard stage added     |

### Validation Rules

- [ ] All required stages present
- [ ] Stage contracts unchanged
- [ ] Schema version current
- [ ] No unapproved modifications

### Output Format

```json
{
  "skill": "pipeline-spec-drift-detection",
  "status": "clean | drift",
  "drift": {
    "missing_stages": [],
    "modified_contracts": ["security-scan"],
    "schema_changes": [],
    "extra_stages": []
  },
  "severity": "medium"
}
```

### Success Criteria

- Accurate pipeline-spec drift detection
- Clear identification of changes

## Sub-skill: Workflow Drift Detection

> **Load trigger:** `"load workflow-drift-detection skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

### Purpose

Detect drift in GitHub Actions workflows.

### Responsibilities

- Compare workflows to template versions
- Detect missing jobs
- Detect modified steps
- Detect trigger changes

### Inputs

- `.github/workflows/`
- Template workflows

### Outputs

- `workflow-drift.json`

### Drift Checks

| Check          | Description                |
| -------------- | -------------------------- |
| Missing job    | Required job removed       |
| Modified step  | Step changed from template |
| Trigger change | Trigger modified           |
| Secret drift   | Secret reference changed   |
| Action version | Action version outdated    |

### Validation Rules

- [ ] All required jobs present
- [ ] No unapproved step modifications
- [ ] Triggers match template
- [ ] Action versions current
- [ ] Secrets unchanged

### Output Format

```json
{
  "skill": "workflow-drift-detection",
  "status": "clean | drift",
  "workflows": {
    "ci.yml": {
      "status": "clean",
      "missing_jobs": [],
      "modified_steps": [],
      "trigger_changes": []
    },
    "cd.yml": {
      "status": "drift",
      "missing_jobs": [],
      "modified_steps": ["deploy-prod"],
      "trigger_changes": ["tags"]
    }
  }
}
```

### Success Criteria

- Accurate workflow drift detection
- Clear identification of changes
