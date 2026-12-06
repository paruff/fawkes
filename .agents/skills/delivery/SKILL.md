---
name: delivery
description: Validate manifests, drift and promotion order, then deliver a deployment PR with a delivery report
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating manifests before deployment
- creating a deployment PR and checking deployment readiness
when_not_to_use:
- reviewing an ArgoCD Application (use argocd-app-review)
- auditing a Helm chart (use helm-chart-audit)
inputs:
  manifests:
    type: list[path]
    description: Kubernetes manifests and GitOps overlays to deliver
  review_findings:
    type: string
    description: review results, if any
outputs:
  delivery_report:
    type: path
    description: delivery-report.json with status pass or fail
  pull_request:
    type: url
    description: deployment PR, only when every check passed
escalation: If any validation or readiness check fails, record status fail in delivery-report.json and stop; never open the PR for a failing delivery
---

# Skill: Delivery

> **Load trigger:** `"load delivery skill"` > **DORA:** Cap 4 (Continuous Delivery)
> **Token cost:** Low

## Purpose

Validate and deliver manifests for deployment.

## Responsibilities

- Validate Kubernetes manifests
- Detect configuration drift
- Test environment promotion
- Validate reconciliation
- Create deployment PRs
- Ensure deployment readiness

## Dependencies

| Skill    | Relationship                    |
| -------- | ------------------------------- |
| `build`  | Consumes manifests and overlays |
| `review` | Validates review findings       |

## Inputs

- Kubernetes manifests (from build)
- GitOps overlays (from build)
- Review findings (from review)

## Outputs

- `delivery-report.json`
- PR (created and ready for merge)

## Process

1. Validate the manifests (see "Manifest Validation").
2. Check drift and promotion order (see "Drift Detection" and "Environment Promotion").
3. Confirm deployment readiness, then write `delivery-report.json` in the output format below.
4. Open the deployment PR only if every check passed.

## Delivery Rules

### Manifest Validation

- [ ] Manifests are valid YAML
- [ ] Required fields present
- [ ] Resource limits defined
- [ ] Security contexts set

### Drift Detection

- [ ] No unauthorized changes
- [ ] GitOps state is authoritative
- [ ] Cluster state matches desired state

### Environment Promotion

- [ ] Dev → Staging → Prod order
- [ ] Configuration differences documented
- [ ] Rollback plan defined

### Deployment Readiness

- [ ] All tests passing
- [ ] Security scan clean
- [ ] Review approved
- [ ] Documentation updated

## Output Format

```json
{
  "skill": "delivery",
  "status": "pass | fail",
  "validation": {
    "manifests_valid": true,
    "drift_detected": false,
    "promotion_ready": true
  },
  "pr": {
    "number": 123,
    "url": "https://github.com/org/repo/pull/123",
    "status": "ready-for-merge"
  },
  "readiness": {
    "tests_passing": true,
    "security_clean": true,
    "review_approved": true
  }
}
```

## Success Criteria

- All manifests valid
- No drift detected
- PR created and ready
- Deployment readiness confirmed
