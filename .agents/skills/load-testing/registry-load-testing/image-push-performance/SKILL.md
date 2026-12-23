---
name: image-push-performance
description: "Measure push latency, throughput and failures when many images are pushed to the registry at once"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- building and pushing images concurrently to measure push latency and throughput
when_not_to_use:
- measuring pulls (use image-pull-performance)
- a full registry load test (use registry-load-testing)
inputs:
  dockerfiles:
    type: string
    description: the Dockerfiles to build and push
  concurrency:
    type: string
    description: the concurrency profile to run
outputs:
  report:
    type: json
    description: push-performance.json with latency, throughput and failures
escalation: If pushes fail on authentication rather than load, stop and report the credential problem instead of a load result
---

# Skill: Image Push Performance Testing

> **Load trigger:** `"load image-push-performance skill"` > **DORA:** Cap 4 (CI/CD Automation)
> **Token cost:** Low

## Purpose

Measure performance of concurrent image pushes.

## Responsibilities

- Build and push images concurrently
- Measure push latency and throughput
- Track failures

## Inputs

- Dockerfiles
- Concurrency profile

## Outputs

- `push-performance.json`

## Push Command

```bash
docker push my-registry/my-app:v1.0.0
```

## Validation Rules

- [ ] Stable push performance at target concurrency
- [ ] Push latency within SLA
- [ ] Error rate < 1%
- [ ] No registry timeouts

## Process

1. Build the images and push them at the target concurrency with the "Push Command".
2. Record latency, throughput and failures, then tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "image-push-performance",
  "status": "pass | fail",
  "concurrency": 10,
  "total_pushes": 100,
  "throughput_per_min": 20,
  "latency": {
    "p50_ms": 5000,
    "p95_ms": 8000,
    "p99_ms": 12000
  },
  "error_rate_percent": 0.5,
  "failures": []
}
```

## Success Criteria

- Stable push performance at target concurrency
