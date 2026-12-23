---
name: argocd-app-review
description: "Review ArgoCD Application manifests for correctness, sync policy, health checks, RBAC, hooks and finalizers"
when_to_use:
- reviewing an Argo CD Application YAML before commit
- debugging an Application's sync failure or degraded health
- auditing Application manifests for platform compliance
when_not_to_use:
- comparing Kustomize overlays or base against overlay (use kustomize-overlay-diff)
- auditing a Helm chart's own templates and values (use helm-chart-audit)
- writing plain Kubernetes manifests that no Application wraps (use kubernetes-manifests)
inputs:
  application:
    type: path
    description: Application YAML inside the repo, ending in .yaml or .yml
  live:
    type: boolean
    description: also diff against the live cluster through argocd-mcp
outputs:
  review:
    type: markdown
    description: findings as ERROR, WARNING and INFO, with an optional live diff
  patches:
    type: yaml
    description: suggested YAML patches for the findings
escalation: If the path does not resolve inside the repo or is not YAML, stop and report the bad path; without cluster access, skip the live diff and say so
---

# Skill: argocd-app-review

## Purpose

Analyze ArgoCD Application manifests for correctness, best practices, and drift detection. Validates sync policies, health checks, RBAC, resource hooks, and finalizers.

## When to Use

- Reviewing ArgoCD Application YAML before commit
- Debugging sync failures or health degradation
- Auditing Application manifests for compliance
- Generating new Applications from golden-path templates

## Capabilities

1. **Manifest Validation** — Check required fields, labels, annotations, spec structure
2. **Sync Policy Review** — Verify automated vs manual, prune, self-heal, retry settings
3. **Health Assessment** — Analyze health checks, custom health Lua scripts, condition checks
4. **RBAC & Security** — Validate service accounts, namespace scoping, finalizers
5. **Drift Detection** — Compare Git manifest vs live cluster state via `argocd-mcp`
6. **Hook Validation** — Check PreSync, Sync, PostSync hooks for correctness

## MCP Tools Used

- `argocd-mcp`: `get_application`, `list_applications`, `get_application_diff`, `sync_application`

## Prompt Template

```
You are an ArgoCD Application reviewer. Analyze the provided Application manifest for:

1. **Required Fields**: metadata.name, metadata.namespace, spec.project, spec.source, spec.destination
2. **Labels**: app.kubernetes.io/name, app.kubernetes.io/instance, app.kubernetes.io/managed-by=argocd
3. **Sync Policy**: automated.prune, automated.selfHeal, retry, syncOptions
4. **Source**: repoURL, targetRevision, path/chart/helm parameters
5. **Destination**: server, namespace
6. **Health**: custom health checks, resource hooks
7. **Finalizers**: resources-finalizer.argocd.argoproj.io

Flag any:
- Missing required fields
- Insecure sync options (Replace=true, Validate=false)
- Missing prune/self-heal for automated sync
- Hardcoded values that should be parameters
- Missing labels/annotations per platform standards
- Incorrect finalizer usage
```

## Process

1. Read the Application and check it against the "Prompt Template" list.
2. With cluster access, take the live diff through the "MCP Tools Used".
3. Follow the numbered "Workflow" and report in the "Output Format".

## Workflow

1. Read the Application YAML (from file or stdin). A file path must resolve inside the repo and end in `.yaml`/`.yml`; otherwise stop and report the bad path.
2. Run static analysis checks
3. If cluster access available, use `argocd-mcp` to get live diff
4. Report findings with severity: ERROR / WARNING / INFO
5. Suggest fixes with concrete YAML patches

## Output Format

```
## ArgoCD Application Review: <name>

### ERRORS (must fix)
- [ ] ...

### WARNINGS (should fix)
- [ ] ...

### INFO (best practices)
- [ ] ...

### Live Cluster Diff (if available)
```
```diff
- live
+ desired
```

### Suggested Patches

```yaml
# patch.yaml
```
```

## Example Usage
```
/argocd-app-review platform/apps/argocd/applications/my-app.yaml
/argocd-app-review --live my-app  # uses argocd-mcp to diff
```
