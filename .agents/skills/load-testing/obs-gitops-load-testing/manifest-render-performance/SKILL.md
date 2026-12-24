---
name: manifest-render-performance
description: "Measure Kustomize and Helm render time across many environments and overlays, and find where it stops scaling"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- rendering every environment repeatedly to measure render time
- finding overlays that render slowly or fail at scale
when_not_to_use:
- measuring GitOps commit rate (use gitops-commit-rate-testing)
- a full OBS GitOps load test (use obs-gitops-load-testing)
inputs:
  manifests:
    type: string
    description: the base manifests to render
  overlays:
    type: string
    description: the overlays to render
outputs:
  report:
    type: json
    description: render-performance.json with render time per overlay
escalation: If an overlay fails to render at all, report the failure for that overlay instead of a render time
---

# Skill: Manifest Render Performance Testing

> **Load trigger:** `"load manifest-render-performance skill"` > **DORA:** Cap 4 (CI/CD Automation)
> **Token cost:** Low

## Purpose

Measure Kustomize/Helm render time under many environments and overlays.

## Responsibilities

- Render all environments repeatedly
- Measure render time
- Identify scaling issues

## Inputs

- Manifests
- Overlays

## Outputs

- `render-performance.json`

## Test Scenario

```bash
# Render all environments 100 times
for i in {1..100}; do
  time kustomize build overlays/dev > /dev/null
  time kustomize build overlays/staging > /dev/null
  time kustomize build overlays/prod > /dev/null
done
```

## Validation Rules

- [ ] Render time predictable
- [ ] No scaling issues
- [ ] All overlays render successfully
- [ ] Render time within SLA

## Process

1. Render each overlay repeatedly as in "Test Scenario" and record the times.
2. Tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "manifest-render-performance",
  "status": "pass | fail",
  "overlays": {
    "dev": { "p50_ms": 100, "p95_ms": 200, "p99_ms": 300 },
    "staging": { "p50_ms": 120, "p95_ms": 250, "p99_ms": 350 },
    "prod": { "p50_ms": 150, "p95_ms": 300, "p99_ms": 400 }
  },
  "scaling_linear": true
}
```

## Success Criteria

- Predictable render time growth with scale
