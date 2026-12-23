---
name: image-pull-performance
description: "Measure pull latency and failures when OBS or validation steps pull many images at once"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- pulling images concurrently to measure latency and failures
when_not_to_use:
- measuring pushes (use image-push-performance)
- a full registry load test (use registry-load-testing)
inputs:
  images:
    type: string
    description: the list of images to pull
outputs:
  report:
    type: json
    description: pull-performance.json with latency and failures
escalation: If pulls fail because an image is missing rather than slow, report the missing images separately from the load result
---

# Skill: Image Pull Performance Testing

> **Load trigger:** `"load image-pull-performance skill"` > **DORA:** Cap 4 (CI/CD Automation)
> **Token cost:** Low

## Purpose

Measure performance of concurrent image pulls used by OBS or validation steps.

## Responsibilities

- Pull images concurrently
- Measure latency
- Track failures

## Inputs

- Image list

## Outputs

- `pull-performance.json`

## Pull Command

```bash
docker pull my-registry/my-app:v1.0.0
```

## Validation Rules

- [ ] Acceptable pull latency under load
- [ ] Error rate < 0.5%
- [ ] No registry timeouts
- [ ] Pull time within SLA

## Process

1. Pull the images in the list concurrently with the "Pull Command".
2. Record latency and failures, then tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "image-pull-performance",
  "status": "pass | fail",
  "concurrency": 50,
  "total_pulls": 500,
  "throughput_per_min": 100,
  "latency": {
    "p50_ms": 2000,
    "p95_ms": 4000,
    "p99_ms": 6000
  },
  "error_rate_percent": 0.1,
  "failures": []
}
```

## Success Criteria

- Acceptable pull latency under load
