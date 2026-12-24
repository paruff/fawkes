---
name: pipeline-throughput-testing
description: "Measure how many pipelines PIPE can run per minute under realistic load, and find scheduling or execution bottlenecks"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- running many pipelines at once to measure throughput
- finding scheduling or execution bottlenecks under load
when_not_to_use:
- profiling behaviour at each concurrency level only (use pipeline-concurrency-profiling)
- breaking latency down by stage only (use pipeline-latency-breakdown)
- load testing the image registry (use registry-load-testing)
inputs:
  pipelines:
    type: string
    description: the pipeline definitions to run
  load_profile:
    type: string
    description: number of pipelines and concurrency to run
outputs:
  report:
    type: json
    description: throughput.json and latency-distribution.json
escalation: Run load only on a cluster set aside for it; if the target is shared or production, stop and ask the platform owner first
---

# Skill: Pipeline Throughput Testing

> **Load trigger:** `"load pipeline-throughput-testing skill"` > **DORA:** Cap 4 (CI/CD Automation)
> **Token cost:** Low

## Purpose

Measure how many pipelines PIPE can execute per unit time under realistic workloads.

## Responsibilities

- Run multiple concurrent pipelines
- Measure pipeline start/end times
- Compute throughput (pipelines/minute)
- Identify bottlenecks in scheduling or execution

## Inputs

- Pipeline definitions
- Load profile (number of pipelines, concurrency)

## Outputs

- `throughput.json`
- `latency-distribution.json`

## Sub-Skills

| Skill                                     | Purpose                                        |
| ----------------------------------------- | ---------------------------------------------- |
| `pipeline-throughput-testing/pipeline-concurrency-profiling` | Characterize behavior at different concurrency |
| `pipeline-throughput-testing/pipeline-latency-breakdown` | Break down latency by stage |

## Load Profile

| Concurrency | Pipelines | Duration |
| ----------- | --------- | -------- |
| 1           | 10        | 5 min    |
| 5           | 50        | 5 min    |
| 10          | 100       | 5 min    |
| 50          | 250       | 5 min    |
| 100         | 500       | 5 min    |

## Validation Rules

- [ ] Stable throughput under target load
- [ ] No starvation or deadlocks
- [ ] No pipeline failures due to load
- [ ] Queue depth within limits

## Process

1. Run the "Load Profile" and the sub-skills in "Sub-Skills".
2. Compute pipelines per minute and tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "pipeline-throughput-testing",
  "status": "pass | fail",
  "throughput": {
    "pipelines_per_minute": 20,
    "total_pipelines": 100,
    "total_time_s": 300
  },
  "latency": {
    "p50_ms": 5000,
    "p95_ms": 8000,
    "p99_ms": 12000
  },
  "bottlenecks": []
}
```

## Success Criteria

- Stable throughput under target load
- No starvation or deadlocks
