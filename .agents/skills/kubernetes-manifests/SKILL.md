---
name: kubernetes-manifests
description: 'Use when editing Kubernetes manifests in platform/ or charts/: required labels, resource limits, security context, probes, pinned images'
license: MIT
compatibility: opencode
when_to_use:
- editing manifests under platform/ or charts/
- adding a Deployment or container
when_not_to_use:
- reviewing an ArgoCD Application (use argocd-app-review)
- auditing a Helm chart (use helm-chart-audit)
inputs:
  manifest:
    type: path
    description: Kubernetes manifest or Helm template being edited
outputs:
  manifest:
    type: path
    description: manifest with labels, limits, security context, probes and a pinned image
escalation: If a workload cannot run as non-root or with a read-only filesystem, stop and report the exception for human review instead of dropping the setting
---

# K8s Manifests — Fawkes

## Process

1. Give every deployment all of the following:

- Labels: `app`, `version`, `component`, `managed-by: fawkes`
- Resource limits (requests + limits)
- Security context: `runAsNonRoot: true`, `readOnlyRootFilesystem: true`
- Liveness + readiness probes
- No `latest` image tags

2. Start from the standard container block below, then run the validation commands at the end.

```yaml
# Standard container block
securityContext:
  runAsNonRoot: true
  runAsUser: 1000
  readOnlyRootFilesystem: true
  allowPrivilegeEscalation: false
resources:
  requests: { cpu: 100m, memory: 128Mi }
  limits: { cpu: 500m, memory: 512Mi }
```

Namespaces: `argocd`, `fawkes-platform`, `fawkes-observability`, `fawkes-cicd`, `fawkes-security`, `fawkes-apps`

Validate:

```bash
python -c "import yaml; yaml.safe_load(open('FILE'))"
grep -L "managed-by: fawkes" platform/apps/*/deployment.yaml
grep -L "limits:" platform/apps/*/deployment.yaml
```
