---
name: argocd-app-review
description: "Review ArgoCD Application manifests for correctness, sync policy, health checks, RBAC, hooks and finalizers"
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
