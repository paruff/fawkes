---
name: obs-gitops-load-testing
description: "Measure how OBS copes with many GitOps updates in a short time: commit rate, repo growth and manifest render time"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- testing OBS under a burst of image or tag promotions
- measuring GitOps commit rate, repo size growth or render time under load
when_not_to_use:
- measuring only commits per minute (use gitops-commit-rate-testing)
- measuring only manifest render time (use manifest-render-performance)
- load testing the image registry (use registry-load-testing)
inputs:
  gitops_repo:
    type: string
    description: the GitOps repo to load
  scenarios:
    type: string
    description: the promotion scenarios to run
outputs:
  report:
    type: json
    description: obs-gitops-load.json and gitops-commit-stats.json
escalation: Run promotion loops only against a scratch copy of the GitOps repo; if the target is the live repo, stop and ask the platform owner first
---

# Skill: OBS GitOps Load Testing

> **Load trigger:** `"load obs-gitops-load-testing skill"` > **DORA:** Cap 4 (CI/CD Automation)
> **Token cost:** Low

## Purpose

Measure how OBS behaves when performing many GitOps updates in a short time.

## Responsibilities

- Trigger many image/tag updates
- Measure commit rate and repo size growth
- Measure manifest rendering time under load

## Inputs

- GitOps repo
- Promotion scenarios

## Outputs

- `obs-gitops-load.json`
- `gitops-commit-stats.json`

## Sub-Skills

| Skill                                | Purpose                      |
| ------------------------------------ | ---------------------------- |
| `obs-gitops-load-testing/gitops-commit-rate-testing` | Measure commits per minute |
| `obs-gitops-load-testing/manifest-render-performance` | Measure manifest render time |

## Validation Rules

- [ ] Stable performance under expected promotion rate
- [ ] No Git repo corruption
- [ ] Commit rate within limits
- [ ] Render time predictable

## Process

1. Run the promotion scenarios and the sub-skills in "Sub-Skills".
2. Record commit rate, repo growth and render time, then tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "obs-gitops-load-testing",
  "status": "pass | fail",
  "commit_rate": {
    "per_minute": 10,
    "total_commits": 100,
    "conflicts": 0
  },
  "repo_size": {
    "initial_mb": 5,
    "final_mb": 8,
    "growth_percent": 60
  },
  "render_time": {
    "p50_ms": 200,
    "p95_ms": 500,
    "p99_ms": 800
  }
}
```

## Success Criteria

- Stable performance under expected promotion rate
- No Git repo corruption
