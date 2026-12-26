---
name: cluster-health
description: "Monitor the health of a Kubernetes cluster: nodes, system pods, control-plane controllers and resource usage"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating node conditions, system pods or control-plane controllers
- checking cluster-wide CPU, memory or pod count against limits
when_not_to_use:
- one service's probes, errors or latency (use service-health)
- services, clusters and GitOps together (use health-monitoring)
inputs:
  state:
    type: string
    description: cluster metrics and kubectl state
outputs:
  report:
    type: json
    description: cluster-health.json with node, system pod and resource figures
escalation: Report a Critical row from "Health Checks", such as a node not Ready for over 5 minutes, at once
---

# Skill: Cluster Health Checks

> **Load trigger:** `"load cluster-health skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Monitor the health of the Kubernetes cluster.

## Responsibilities

- Validate node health
- Validate pod health
- Validate controller health
- Validate resource usage

## Inputs

- Cluster metrics
- kubectl state

## Outputs

- `cluster-health.json`

## Health Checks

### Node Health

| Check           | Healthy | Warning       | Critical      |
| --------------- | ------- | ------------- | ------------- |
| Ready condition | True    | False < 5 min | False > 5 min |
| Memory pressure | False   | True          | True > 5 min  |
| Disk pressure   | False   | True          | True > 5 min  |
| PID pressure    | False   | True          | True > 5 min  |

### System Pods

| Namespace     | Expected Status |
| ------------- | --------------- |
| kube-system   | All Running     |
| cert-manager  | All Running     |
| ingress-nginx | All Running     |
| monitoring    | All Running     |

### Controller Health

| Controller              | Healthy | Unhealthy  |
| ----------------------- | ------- | ---------- |
| kube-apiserver          | Running | NotRunning |
| kube-controller-manager | Running | NotRunning |
| kube-scheduler          | Running | NotRunning |
| etcd                    | Running | NotRunning |

### Resource Usage

| Resource       | Healthy | Warning | Critical |
| -------------- | ------- | ------- | -------- |
| Cluster CPU    | < 70%   | 70-85%  | > 85%    |
| Cluster Memory | < 70%   | 70-85%  | > 85%    |
| Pod count      | < 100   | 100-200 | > 200    |

## Process

1. Check each node against "Node Health".
2. Check "System Pods" and "Controller Health".
3. Rate "Resource Usage" and report in the "Output Format".

## Output Format

```json
{
  "skill": "cluster-health",
  "cluster": "production",
  "status": "healthy",
  "nodes": { "total": 5, "ready": 5 },
  "system_pods": { "total": 15, "running": 15 },
  "resources": {
    "cpu_percent": 65,
    "memory_percent": 70,
    "pod_count": 85
  }
}
```

## Success Criteria

- Accurate cluster health reporting
- Node and pod issues detected
- Resource usage tracked
