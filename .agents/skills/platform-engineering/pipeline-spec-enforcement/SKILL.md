---
name: pipeline-spec-enforcement
description: "Ensure every Fawkes project adheres to pipeline-spec.yaml, guaranteeing consistency across all services. Use when validating pipeline structure, required stages, or stage ordering."
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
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

```json
{
  "skill": "pipeline-spec-enforcement",
  "status": "pass | fail",
  "spec_version": "1.0",
  "stages": {
    "present": ["lint", "unit-test", "build", "security-scan", "publish", "deploy"],
    "missing": ["integration-test"],
    "invalid": []
  },
  "schema_valid": true
}
```

## Success Criteria

- No missing or invalid stages
- No schema violations

## Sub-skill: Artifact Contract Validation

> **Load trigger:** `"load artifact-contract-validation skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

### Purpose

Ensure all required artifacts are produced and consumed correctly.

### Responsibilities

- Validate version.json
- Validate SBOM
- Validate signatures
- Validate manifest outputs

### Inputs

- Build artifacts

### Outputs

- `artifact-contracts.json`

### Required Artifacts

| Artifact       | Produced By   | Consumed By     | Format         |
| -------------- | ------------- | --------------- | -------------- |
| `version.json` | build         | publish, deploy | JSON           |
| `sbom.json`    | security-scan | release         | SPDX/CycloneDX |
| `image_digest` | build         | deploy          | sha256         |
| `signature`    | publish       | deploy          | Cosign         |
| `manifests`    | build         | deploy          | YAML           |
| `CHANGELOG.md` | changelog     | release         | Markdown       |

### Validation Rules

- [ ] All required artifacts exist
- [ ] Artifact formats valid
- [ ] Artifacts passed correctly between stages
- [ ] No missing artifacts at publish/deploy

### Output Format

```json
{
  "skill": "artifact-contract-validation",
  "status": "pass | fail",
  "artifacts": {
    "version.json": "present",
    "sbom.json": "present",
    "image_digest": "present",
    "signature": "present",
    "manifests": "present"
  },
  "missing": []
}
```

### Success Criteria

- All required artifacts present and valid
- Correct artifact flow between stages

## Sub-skill: Stage Contract Validation

> **Load trigger:** `"load stage-contract-validation skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

### Purpose

Ensure each pipeline stage meets Fawkes contract requirements.

### Responsibilities

- Validate inputs/outputs for each stage
- Validate artifact passing between stages
- Validate stage dependencies

### Inputs

- `pipeline-spec.yaml`

### Outputs

- `stage-contracts.json`

### Stage Contracts

| Stage              | Required Inputs     | Required Outputs           |
| ------------------ | ------------------- | -------------------------- |
| `lint`             | Source code         | Lint report                |
| `unit-test`        | Source code         | Test results, coverage     |
| `build`            | Source code, deps   | Container image, manifests |
| `security-scan`    | Image, source       | Scan report                |
| `integration-test` | Image, test config  | Test results               |
| `e2e-test`         | Image, env config   | Test results               |
| `publish`          | Image, version.json | Registry digest            |
| `deploy`           | Manifests, version  | Deployment status          |

### Validation Rules

- [ ] Each stage has defined inputs
- [ ] Each stage has defined outputs
- [ ] Upstream outputs match downstream inputs
- [ ] No broken artifact chains
- [ ] Dependencies respected

### Output Format

```json
{
  "skill": "stage-contract-validation",
  "status": "pass | fail",
  "stages_validated": 8,
  "contracts": {
    "lint": "pass",
    "unit-test": "pass",
    "build": "pass",
    "security-scan": "pass",
    "publish": "pass",
    "deploy": "pass"
  },
  "broken_chains": []
}
```

### Success Criteria

- All stage contracts satisfied
- No broken artifact chains
