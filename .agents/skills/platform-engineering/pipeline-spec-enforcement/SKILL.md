---
name: pipeline-spec-enforcement
description: "Ensure a Fawkes project adheres to pipeline-spec.yaml: required stages, stage order, artifacts and environments"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating pipeline structure, required stages or stage ordering
when_not_to_use:
- editing CI workflows (use github-actions)
inputs:
  pipeline_spec:
    type: path
    description: pipeline-spec.yaml of the project
outputs:
  pipeline_spec_report:
    type: json
    description: pipeline-spec-report.json
  missing_stages:
    type: text
    description: missing-stages.txt
escalation: If the input is missing or ambiguous, stop and ask instead of guessing

---

# Skill: Pipeline Spec Enforcement

> **Load trigger:** `"load pipeline-spec-enforcement skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

## Purpose

Ensure every Fawkes project adheres to pipeline-spec.yaml, guaranteeing consistency across all services.

## Responsibilities

- Validate pipeline-spec.yaml structure
- Validate required stages (unit, integration, e2e, security, etc.)
- Validate stage ordering
- Validate required artifacts (version.json, SBOM, signatures)
- Validate environment definitions

## Inputs

- `pipeline-spec.yaml`
- Project repo

## Outputs

- `pipeline-spec-report.json`
- `missing-stages.txt`

## Required Stages

| Stage              | Required    | Order |
| ------------------ | ----------- | ----- |
| `lint`             | Yes         | 1     |
| `unit-test`        | Yes         | 2     |
| `build`            | Yes         | 3     |
| `security-scan`    | Yes         | 4     |
| `integration-test` | Conditional | 5     |
| `e2e-test`         | Conditional | 6     |
| `publish`          | Yes         | 7     |
| `deploy`           | Yes         | 8     |

## Validation Rules

- [ ] pipeline-spec.yaml exists
- [ ] Schema valid
- [ ] All required stages present
- [ ] Stages in correct order
- [ ] Required artifacts defined
- [ ] Environments defined

## Tools

- yq
- JSON schema validator

## Output Format

Example output: [`examples/pipeline-spec-enforcement.json`](examples/pipeline-spec-enforcement.json)

## Success Criteria

- No missing or invalid stages
- No schema violations

## Process

1. Validate the schema of pipeline-spec.yaml.
2. Check required stages are present and in order.
3. Run Artifact and Stage Contract validation (see sub-skills.md).
4. Write pipeline-spec-report.json and missing-stages.txt.

## Sub-skills

[`sub-skills.md`](sub-skills.md) holds: Artifact Contract Validation, Stage Contract Validation. Load it when the task names one of them.
