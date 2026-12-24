---
name: remediation-action-execution
description: "Run one remediation action, such as a pod restart, rollback, GitOps sync or clearing a stuck resource, with health checks around it"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- restarting a pod or rolling back a deployment
- triggering a GitOps reconciliation
- clearing a resource stuck in Terminating
when_not_to_use:
- deciding whether a failure can be auto-remediated (use signature-matching)
- a whole remediation from incident to report (use auto-remediation)
inputs:
  match:
    type: string
    description: signature-match.json with the chosen remediation
  context:
    type: string
    description: the cluster and namespace to act in
outputs:
  report:
    type: json
    description: remediation-action.json with the action, its result and the health before and after
escalation: When the action fails 3 times, or health is worse afterwards, stop and hand the incident to a human
---

# Skill: Remediation Action Execution

> **Load trigger:** `"load remediation-action-execution skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Execute automated remediation actions.

## Responsibilities

- Restart pods
- Roll back deployments
- Trigger GitOps reconciliation
- Clear stuck resources

## Inputs

- `signature-match.json`
- Cluster context

## Outputs

- `remediation-action.json`

## Action Types

### Restart Pod

```bash
kubectl delete pod <pod-name> -n <namespace>
```

### Rollback Deployment

```bash
kubectl rollout undo deployment/<name> -n <namespace>
# or
flux suspend kustomization <name> && flux resume kustomization <name>
```

### GitOps Reconciliation

```bash
flux reconcile kustomization <name> -n <namespace>
# or
argocd app sync <app-name>
```

### Clear Stuck Resource

```bash
kubectl patch pod <name> -n <namespace> -p '{"metadata":{"finalizers":[]}}'
```

## Execution Rules

- [ ] Pre-action health check recorded
- [ ] Action executed with timeout (30s default)
- [ ] Post-action health check performed
- [ ] Rollback if action fails
- [ ] Maximum 3 attempts per action

## Process

1. Record the health check required by "Execution Rules".
2. Run the matching command from "Action Types" with its timeout.
3. Check health again and report in the "Output Format".

## Output Format

```json
{
  "skill": "remediation-action-execution",
  "action": "restart-pod",
  "target": "pod/my-app-abc123",
  "namespace": "production",
  "result": "success",
  "pre_action_health": "unhealthy",
  "post_action_health": "healthy",
  "duration_ms": 5000,
  "attempts": 1
}
```

## Success Criteria

- Remediation executed safely
- Health restored
- Actions logged
