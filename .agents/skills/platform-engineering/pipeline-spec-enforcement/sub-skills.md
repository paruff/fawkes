# pipeline-spec-enforcement: sub-skills

Moved out of `SKILL.md` to keep it short; same content.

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

Example output: [`examples/artifact-contract-validation.json`](examples/artifact-contract-validation.json)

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

Example output: [`examples/stage-contract-validation.json`](examples/stage-contract-validation.json)

### Success Criteria

- All stage contracts satisfied
- No broken artifact chains
