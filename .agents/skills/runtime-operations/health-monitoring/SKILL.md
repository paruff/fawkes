---
name: health-monitoring
description: "Monitor the health of services, clusters and pipelines: readiness and liveness, rollout health, cluster health and GitOps reconciliation"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- checking readiness and liveness probes, rollout status, cluster health or GitOps sync across a platform
- finding which components are degraded
when_not_to_use:
- one service only (use service-health)
- cluster nodes, system pods and controllers only (use cluster-health)
- correcting a difference between git and the cluster (use drift-detection)
inputs:
  state:
    type: string
    description: cluster state, metrics and GitOps status
outputs:
  report:
    type: json
    description: health-report.json, plus degraded-components.txt listing each degraded component
escalation: Flag a degraded service as soon as it is found, as "Monitoring Rules" says, rather than at the end of the check
---

# Skill: Health Monitoring

> **Load trigger:** `"load health-monitoring skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Continuously monitor the health of services, clusters, and pipelines.

## Responsibilities

- Validate readiness/liveness probes
- Validate rollout health
- Validate cluster health
- Validate GitOps reconciliation health

## Inputs

- Cluster state
- Metrics
- GitOps status

## Outputs

- `health-report.json`
- `degraded-components.txt`

## Sub-Skills

| Skill                              | Purpose                           |
| ---------------------------------- | --------------------------------- |
| `health-monitoring/service-health` | Monitor individual service health |
| `health-monitoring/cluster-health` | Monitor cluster-level health      |

## Health Checks

| Check           | Healthy  | Degraded     | Unhealthy |
| --------------- | -------- | ------------ | --------- |
| Readiness probe | Passing  | Intermittent | Failing   |
| Liveness probe  | Passing  | N/A          | Failing   |
| Rollout status  | Complete | In progress  | Failed    |
| GitOps sync     | Synced   | Behind       | Error     |

## Monitoring Rules

- [ ] Service health checked every 30 seconds
- [ ] Cluster health checked every 1 minute
- [ ] GitOps health checked every 1 minute
- [ ] Degraded services flagged immediately

## Process

1. Run service-health and cluster-health from "Sub-Skills".
2. Rate each check against "Health Checks" and follow "Monitoring Rules".
3. Report in the "Output Format" and list degraded components.

## Output Format

```json
{
  "skill": "health-monitoring",
  "overall_status": "healthy",
  "services": {
    "my-app": { "status": "healthy", "replicas": 3, "ready": 3 },
    "worker": { "status": "degraded", "replicas": 3, "ready": 2 }
  },
  "cluster": { "status": "healthy", "nodes": 5, "ready": 5 },
  "gitops": { "status": "synced", "last_sync": "2025-01-15T10:30:00Z" }
}
```

## Success Criteria

- Accurate health assessment
- Degraded components identified
- Timely detection
