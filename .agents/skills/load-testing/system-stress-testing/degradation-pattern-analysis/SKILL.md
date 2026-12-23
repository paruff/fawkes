---
name: degradation-pattern-analysis
description: "Raise load step by step and record how latency, errors and throughput degrade, to find the tipping point"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- raising load in steps to chart how the platform degrades
- finding the load at which errors or latency jump
when_not_to_use:
- profiling CPU, memory and I/O (use resource-usage-profiling)
- a full stress run across all scenarios (use system-stress-testing)
inputs:
  load_profile:
    type: string
    description: the load steps to run
outputs:
  report:
    type: json
    description: degradation-curve.json with latency, error rate and throughput per step
escalation: If the system fails outright before the curve can be drawn, stop raising load and report the step where it failed
---

# Skill: Degradation Pattern Analysis

> **Load trigger:** `"load degradation-pattern-analysis skill"` > **DORA:** Cap 5 (Operational Resilience)
> **Token cost:** Low

## Purpose

Understand how the system degrades as load increases.

## Responsibilities

- Incrementally increase load
- Observe latency, error rate, and throughput
- Identify tipping points

## Inputs

- Load profile

## Outputs

- `degradation-curve.json`

## Load Increments

| Load Level | Pipelines | Expected Latency | Expected Error Rate |
| ---------- | --------- | ---------------- | ------------------- |
| 10%        | 10        | 5s               | 0%                  |
| 25%        | 25        | 6s               | 0%                  |
| 50%        | 50        | 8s               | 0.5%                |
| 75%        | 75        | 12s              | 2%                  |
| 100%       | 100       | 20s              | 5%                  |
| 125%       | 125       | 30s              | 10%                 |
| 150%       | 150       | 45s              | 20%                 |

## Validation Rules

- [ ] Degradation curve characterized
- [ ] Tipping point identified
- [ ] No catastrophic failure
- [ ] Recovery after load reduction

## Process

1. Run each step in "Load Increments" and record latency, error rate and throughput.
2. Reduce the load, check recovery, and tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "degradation-pattern-analysis",
  "status": "pass | fail",
  "curve": [
    {
      "load_percent": 10,
      "latency_s": 5,
      "error_rate_percent": 0,
      "throughput": 10
    },
    {
      "load_percent": 50,
      "latency_s": 8,
      "error_rate_percent": 0.5,
      "throughput": 48
    },
    {
      "load_percent": 100,
      "latency_s": 20,
      "error_rate_percent": 5,
      "throughput": 90
    },
    {
      "load_percent": 150,
      "latency_s": 45,
      "error_rate_percent": 20,
      "throughput": 100
    }
  ],
  "tipping_point_percent": 100,
  "catastrophic_failure": false
}
```

## Success Criteria

- Well-characterized degradation curve
- Tipping point identified
