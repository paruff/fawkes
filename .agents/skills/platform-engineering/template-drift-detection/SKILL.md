---
name: template-drift-detection
description: Detect drift between a project and its golden-path template across pipeline spec and workflows
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- detecting drift between a project and its golden-path template
when_not_to_use:
- scaffolding a new service (use golden-path-template)
inputs:
  project_repo:
    type: path
    description: Project repository
  template_manifest:
    type: path
    description: Template manifest
outputs:
  drift_report:
    type: json
    description: template-drift.json
escalation: If the input is missing or ambiguous, stop and ask instead of guessing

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

Example output: [`examples/template-drift-detection.json`](examples/template-drift-detection.json)

## Success Criteria

- Accurate drift detection
- Clear severity assessment

## Process

1. Compare the project to the template manifest per Drift Categories.
2. Run Pipeline Spec and Workflow drift checks (see sub-skills.md).
3. Write the drift report.

## Sub-skills

[`sub-skills.md`](sub-skills.md) holds: Pipeline Spec Drift Detection, Workflow Drift Detection. Load it when the task names one of them.
