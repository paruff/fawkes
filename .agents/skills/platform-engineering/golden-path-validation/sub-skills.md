# golden-path-validation: sub-skills

Moved out of `SKILL.md` to keep it short; same content.

## Sub-skill: Template Compliance

> **Load trigger:** `"load template-compliance skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

### Purpose

Ensure project structure matches uFawkesAI template.

### Responsibilities

- Validate directory structure
- Validate required files
- Validate required workflows

### Inputs

- Project repo
- Template manifest

### Outputs

- `template-compliance.json`

### Required Structure

```
project/
├── src/                    # Source code
├── tests/                  # Test files
├── manifests/              # K8s manifests
├── overlays/               # Kustomize overlays
│   ├── dev/
│   ├── staging/
│   └── prod/
├── .github/workflows/      # CI/CD workflows
├── .devcontainer/          # Dev environment
├── pipeline-spec.yaml      # Pipeline definition
├── version.json            # Version tracking
├── Dockerfile              # Container build
└── README.md               # Documentation
```

### Validation Rules

- [ ] All required directories exist
- [ ] All required files exist
- [ ] Directory structure matches template
- [ ] No extra top-level directories

### Output Format

Example output: [`examples/template-compliance.json`](examples/template-compliance.json)

### Success Criteria

- No missing template components
- Structure matches template exactly

## Sub-skill: Workflow Compliance

> **Load trigger:** `"load workflow-compliance skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

### Purpose

Ensure GitHub Actions workflows follow Fawkes conventions.

### Responsibilities

- Validate workflow naming
- Validate required jobs
- Validate required triggers
- Validate artifact passing

### Inputs

- `.github/workflows/`

### Outputs

- `workflow-compliance.json`

### Required Workflows

| Workflow | Trigger           | Required Jobs                           |
| -------- | ----------------- | --------------------------------------- |
| `ci.yml` | push, PR          | lint, test, build, security             |
| `cd.yml` | push to main, tag | deploy-dev, deploy-staging, deploy-prod |

### Workflow Naming Convention

- lowercase, kebab-case
- `.yml` extension
- Descriptive name in workflow header

### Validation Rules

- [ ] Required workflows exist
- [ ] Workflow names follow convention
- [ ] Required triggers defined
- [ ] Required jobs present
- [ ] Artifacts passed between jobs
- [ ] Secrets referenced correctly

### Output Format

Example output: [`examples/workflow-compliance.json`](examples/workflow-compliance.json)

### Success Criteria

- All workflows compliant
- No naming violations
- All required jobs present
