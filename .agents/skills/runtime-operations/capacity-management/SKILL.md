---
name: capacity-management
description: "Track cluster and service capacity, find resource saturation and recommend scaling"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- reviewing CPU, memory, disk or network capacity for a cluster or service
- deciding whether a service needs to scale
when_not_to_use:
- only detecting saturation (use resource-saturation)
- only writing scaling recommendations from a saturation report (use scaling-recommendation)
inputs:
  metrics:
    type: string
    description: CPU, memory, disk and network metrics
  cluster:
    type: string
    description: the current cluster state
outputs:
  report:
    type: json
    description: capacity-report.json, plus scaling-recommendations.json
escalation: When a resource is past its Critical threshold, raise it with the owning team before recommending any scaling
---

# Skill: Capacity & Resource Management

> **Load trigger:** `"load capacity-management skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Monitor and manage cluster and service capacity.

## Responsibilities

- Track CPU/memory usage
- Detect resource saturation
- Recommend scaling actions
- Trigger auto-scaling

## Inputs

- Metrics (CPU, memory, disk, network)
- Cluster state

## Outputs

- `capacity-report.json`
- `scaling-recommendations.json`

## Sub-Skills

| Skill                            | Purpose                    |
| -------------------------------- | -------------------------- |
| `capacity-management/resource-saturation` | Detect resource saturation |
| `capacity-management/scaling-recommendation` | Recommend scaling actions |

## Capacity Thresholds

| Resource     | Healthy | Warning | Critical |
| ------------ | ------- | ------- | -------- |
| CPU usage    | < 70%   | 70-85%  | > 85%    |
| Memory usage | < 70%   | 70-85%  | > 85%    |
| Disk usage   | < 70%   | 70-85%  | > 85%    |
| Network      | < 50%   | 50-75%  | > 75%    |

## Scaling Rules

| Condition               | Action                 |
| ----------------------- | ---------------------- |
| CPU > 80% for 5 min     | Scale up replicas      |
| Memory > 80% for 5 min  | Increase memory limits |
| CPU < 20% for 30 min    | Scale down replicas    |
| Node count insufficient | Add nodes              |

## Process

1. Check each resource against "Capacity Thresholds".
2. Run resource-saturation and scaling-recommendation from "Sub-Skills".
3. Apply "Scaling Rules" and report in the "Output Format".

## Output Format

```json
{
  "skill": "capacity-management",
  "cluster": "production",
  "nodes": 5,
  "capacity": {
    "cpu": { "total": "20 cores", "used": "14 cores", "percent": 70 },
    "memory": { "total": "80Gi", "used": "56Gi", "percent": 70 }
  },
  "services": [
    {
      "name": "my-app",
      "cpu_percent": 45,
      "memory_percent": 60,
      "replicas": 3,
      "scaling_needed": false
    }
  ]
}
```

## Success Criteria

- Accurate capacity insights
- Saturation detected
- Scaling recommendations provided
