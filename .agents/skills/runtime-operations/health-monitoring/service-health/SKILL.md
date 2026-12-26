---
name: service-health
description: "Monitor the health of one service: readiness and liveness probes, error rate, latency and resource use"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating a service's probes, error rate or latency
- checking why a service's pods are Pending, Failed or crash-looping
when_not_to_use:
- cluster nodes, system pods and controllers (use cluster-health)
- services, clusters and GitOps together (use health-monitoring)
inputs:
  service:
    type: string
    description: the service to check, with its metrics and kubectl status
outputs:
  report:
    type: json
    description: service-health.json with replicas, probes and metrics
escalation: Flag a service that is Unhealthy or past a Critical threshold at once, as "Success Criteria" says
---

# Skill: Service Health Checks

> **Load trigger:** `"load service-health skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Monitor the health of individual services.

## Responsibilities

- Validate readiness probes
- Validate liveness probes
- Validate error rates
- Validate latency

## Inputs

- Service metrics
- kubectl status

## Outputs

- `service-health.json`

## Health Checks

### Probe Validation

| Probe     | Healthy | Unhealthy        |
| --------- | ------- | ---------------- |
| Readiness | Ready   | NotReady         |
| Liveness  | Running | CrashLoopBackOff |
| Startup   | Started | Failed           |

### Metric Thresholds

| Metric       | Healthy | Warning    | Critical |
| ------------ | ------- | ---------- | -------- |
| Error rate   | < 1%    | 1-5%       | > 5%     |
| Latency p99  | < 500ms | 500-1000ms | > 1000ms |
| CPU usage    | < 70%   | 70-85%     | > 85%    |
| Memory usage | < 70%   | 70-85%     | > 85%    |

### Pod Status

| Status    | Health    |
| --------- | --------- |
| Running   | Healthy   |
| Pending   | Degraded  |
| Succeeded | N/A (job) |
| Failed    | Unhealthy |
| Unknown   | Unhealthy |

## Process

1. Check the probes against "Probe Validation".
2. Rate the metrics against "Metric Thresholds".
3. Map the pod status with "Pod Status" and report in the "Output Format".

## Output Format

```json
{
  "skill": "service-health",
  "service": "my-app",
  "status": "healthy",
  "replicas": { "desired": 3, "ready": 3, "available": 3 },
  "probes": { "readiness": "passing", "liveness": "passing" },
  "metrics": {
    "error_rate": 0.5,
    "latency_p99_ms": 250,
    "cpu_percent": 45,
    "memory_percent": 60
  }
}
```

## Success Criteria

- Accurate service health reporting
- All health checks documented
- Issues flagged immediately
