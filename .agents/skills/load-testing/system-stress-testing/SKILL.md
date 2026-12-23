---
name: system-stress-testing
description: "Push PIPE, OBS, GitOps and the registry past expected limits to learn how the platform fails and recovers"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- stressing the whole platform beyond its expected load
- learning failure modes, saturation signals and recovery
when_not_to_use:
- measuring only how latency and errors rise with load (use degradation-pattern-analysis)
- profiling only CPU, memory and I/O (use resource-usage-profiling)
- measuring normal pipeline throughput (use pipeline-throughput-testing)
inputs:
  system:
    type: string
    description: the platform under test
  scenarios:
    type: string
    description: the stress scenarios to run
outputs:
  report:
    type: json
    description: stress-report.json and saturation-metrics.json
escalation: Stress only a cluster set aside for it; if the target is shared or production, stop and ask the platform owner first
---

# Skill: System Stress & Saturation Testing

> **Load trigger:** `"load system-stress-testing skill"` > **DORA:** Cap 5 (Operational Resilience)
> **Token cost:** Low

## Purpose

Push PIPE + OBS + GitOps + registry to and beyond expected limits to understand failure modes.

## Responsibilities

- Run high-concurrency pipelines
- Trigger many GitOps updates
- Stress registry and cluster
- Observe degradation patterns

## Inputs

- Full system
- Stress scenarios

## Outputs

- `stress-report.json`
- `saturation-metrics.json`

## Sub-Skills

| Skill                          | Purpose                             |
| ------------------------------ | ----------------------------------- |
| `system-stress-testing/resource-usage-profiling` | Profile CPU, memory, I/O under load |
| `system-stress-testing/degradation-pattern-analysis` | Analyze degradation patterns |

## Stress Scenarios

| Scenario                  | Load                  | Duration |
| ------------------------- | --------------------- | -------- |
| High pipeline concurrency | 100 concurrent        | 30 min   |
| Rapid GitOps updates      | 50 commits/min        | 15 min   |
| Registry saturation       | 100 concurrent pushes | 10 min   |
| Combined stress           | All of the above      | 30 min   |

## Validation Rules

- [ ] Controlled degradation (no catastrophic failure)
- [ ] Clear saturation signals
- [ ] System recovers after stress
- [ ] No data corruption

## Process

1. Run the "Stress Scenarios" and the sub-skills in "Sub-Skills".
2. Watch recovery after each scenario and tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "system-stress-testing",
  "status": "pass | fail",
  "scenarios": {
    "high_concurrency": {
      "throughput": 50,
      "error_rate": 2,
      "degradation": "gradual"
    },
    "rapid_gitops": { "commits_per_min": 50, "conflicts": 0 },
    "registry_saturation": { "throughput": 80, "error_rate": 5 }
  },
  "system_recovery": true,
  "data_integrity": "preserved"
}
```

## Success Criteria

- Controlled degradation (no catastrophic failure)
- Clear saturation signals
