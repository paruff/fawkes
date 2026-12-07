# template-drift-detection: sub-skills

Moved out of `SKILL.md` to keep it short; same content.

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

Example output: [`examples/pipeline-spec-drift-detection.json`](examples/pipeline-spec-drift-detection.json)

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

Example output: [`examples/workflow-drift-detection.json`](examples/workflow-drift-detection.json)

### Success Criteria

- Accurate workflow drift detection
- Clear identification of changes
