---
name: gitops-commit-rate-testing
description: "Measure how many commits OBS can push to the GitOps repo per minute without conflicts or failures"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- running a promotion loop to measure GitOps commits per minute
- finding where commits start to conflict or fail
when_not_to_use:
- measuring manifest render time (use manifest-render-performance)
- a full OBS GitOps load test (use obs-gitops-load-testing)
inputs:
  gitops_repo:
    type: string
    description: a scratch copy of the GitOps repo
outputs:
  report:
    type: json
    description: commit-rate.json with commits per minute, conflicts and failures
escalation: If the target is the live GitOps repo rather than a scratch copy, stop before the loop and ask the platform owner
---

# Skill: GitOps Commit Rate Testing

> **Load trigger:** `"load gitops-commit-rate-testing skill"` > **DORA:** Cap 4 (CI/CD Automation)
> **Token cost:** Low

## Purpose

Measure how many commits OBS can safely push per minute.

## Responsibilities

- Run promotion loops
- Measure commit frequency
- Detect conflicts or failures

## Inputs

- GitOps repo

## Outputs

- `commit-rate.json`

## Test Scenario

```bash
# Simulate rapid promotions
for i in {1..100}; do
  yq -i ".spec.template.spec.containers[0].image = \"app:v${i}\"" deployment.yaml
  git add . && git commit -m "promote v${i}"
done
```

## Validation Rules

- [ ] No excessive conflicts
- [ ] Commit rate stable
- [ ] No repo corruption
- [ ] All commits valid

## Process

1. Run the loop in "Test Scenario" against a scratch copy of the repo.
2. Record commit frequency, conflicts and failures, then tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "gitops-commit-rate-testing",
  "status": "pass | fail",
  "commits_per_minute": 10,
  "total_commits": 100,
  "conflicts": 0,
  "failures": 0,
  "repo_valid": true
}
```

## Success Criteria

- No excessive conflicts
- Commit rate stable
