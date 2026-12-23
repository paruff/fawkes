---
name: registry-load-testing
description: "Understand how PIPE and OBS behave when many images are pushed and pulled at once, by measuring registry latency and errors"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- load testing the image registry with concurrent pushes and pulls
- checking registry response times and error rates under load
when_not_to_use:
- measuring only push performance (use image-push-performance)
- measuring only pull performance (use image-pull-performance)
- load testing the pipeline as a whole (use pipeline-throughput-testing)
inputs:
  registry:
    type: string
    description: the local or remote registry under test
  images:
    type: string
    description: the image build definitions to push
outputs:
  report:
    type: json
    description: registry-load.json and error-rate.json
escalation: Run this only against a registry set aside for load tests; if it is shared or production, stop and ask the platform owner first
---

# Skill: Registry Load Testing

> **Load trigger:** `"load registry-load-testing skill"` > **DORA:** Cap 4 (CI/CD Automation)
> **Token cost:** Low

## Purpose

Understand how PIPE and OBS behave when pushing/pulling many images under load.

## Responsibilities

- Push many images concurrently
- Pull images for validation
- Measure registry response times and error rates

## Inputs

- Local or remote registry
- Image build definitions

## Outputs

- `registry-load.json`
- `error-rate.json`

## Sub-Skills

| Skill                            | Purpose                             |
| -------------------------------- | ----------------------------------- |
| `registry-load-testing/image-push-performance` | Measure concurrent push performance |
| `registry-load-testing/image-pull-performance` | Measure concurrent pull performance |

## Validation Rules

- [ ] Acceptable error rate under target load
- [ ] No registry saturation causing pipeline failure
- [ ] Response times within SLA

## Process

1. Run the sub-skills in "Sub-Skills" for pushes and pulls.
2. Tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "registry-load-testing",
  "status": "pass | fail",
  "push": {
    "throughput_per_min": 20,
    "p50_ms": 5000,
    "error_rate_percent": 0.5
  },
  "pull": {
    "throughput_per_min": 50,
    "p50_ms": 2000,
    "error_rate_percent": 0.1
  },
  "total_images": 100
}
```

## Success Criteria

- Acceptable error rate under target load
- No registry saturation
