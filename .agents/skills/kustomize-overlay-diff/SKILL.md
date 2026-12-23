---
name: kustomize-overlay-diff
description: "Compare Kustomize overlays (base vs env, env vs env) to detect drift, missing patches and configuration divergence"
when_to_use:
- verifying dev, staging and prod overlay parity
- detecting live cluster changes that are not in Git
- reviewing overlay changes before a PR merges
- auditing what each overlay changes from its base
when_not_to_use:
- auditing a Helm chart (use helm-chart-audit)
- reviewing an Argo CD Application's sync policy or health (use argocd-app-review)
inputs:
  component:
    type: path
    description: component directory with base/ and overlays/
  overlays:
    type: list[string]
    description: overlays to compare, pairwise
  live:
    type: boolean
    description: also diff the build against the live cluster
outputs:
  diff_report:
    type: markdown
    description: differences per overlay pair in table form
  patches:
    type: yaml
    description: suggested patches to align the overlays
escalation: If kustomize build fails for an overlay, stop and report the error for that overlay; without cluster access, skip the live diff and say so
---

# Skill: kustomize-overlay-diff

## Purpose

Compare Kustomize overlays (base vs env, env vs env) to detect drift, missing patches, and configuration divergence.

## When to Use

- Verifying dev/staging/prod parity
- Detecting manual cluster changes not in Git
- Reviewing overlay changes before PR merge
- Auditing base vs overlay customizations

## Capabilities

1. **Overlay Comparison** — `kustomize build overlay1 | diff -u - kustomize build overlay2`
2. **Base vs Overlay** — Show what each overlay adds/changes/removes
3. **Drift Detection** — Compare `kustomize build` output vs live cluster (`kubectl get -o yaml`)
4. **Patch Analysis** — List all patches, strategic merges, JSON patches
5. **Resource Inventory** — Count resources by kind, namespace per overlay
6. **Variable Substitution** — Verify `replacements`, `vars`, `configMapGenerator`, `secretGenerator`

## MCP Tools Used

- `kubernetes` (mcp-server-kubernetes): `kustomize_build`, live resource fetch

## Prompt Template

```
You are a Kustomize overlay auditor. Compare overlays for <component>:

### Structure
```
component/
├── base/
│   ├── kustomization.yaml
│   ├── deployment.yaml
│   └── service.yaml
├── overlays/
│   ├── dev/
│   │   ├── kustomization.yaml
│   │   └── patches/
│   ├── staging/
│   └── prod/
```

### Comparison Checks
- [ ] **Common base**: All overlays reference same base
- [ ] **Namespace**: Each overlay sets unique namespace
- [ ] **Replicas**: Dev=1, Staging=2, Prod=3+ (or HPA)
- [ ] **Resources**: CPU/memory scaled per env
- [ ] **Images**: Dev=latest, Staging=rc, Prod=semver
- [ ] **Ingress**: Dev=dev.domain, Staging=staging.domain, Prod=domain
- [ ] **Secrets**: Different per env (ExternalSecret refs)
- [ ] **ConfigMaps**: Env-specific config

### Patch Analysis
For each patch in overlays/*/patches/:
- [ ] Target exists in base (kind/name/namespace match)
- [ ] Patch type: strategic merge / JSON 6902 / strategic merge
- [ ] Patch applies cleanly (`kustomize build` succeeds)
- [ ] No conflicting patches on same field

### Drift Detection (Live vs Git)
```bash
kustomize build overlays/prod | kubectl diff -f -
```
- [ ] No unexpected additions in live
- [ ] No missing resources in live
- [ ] No field differences (replicas, image, env vars)

### Common Drift Patterns

- Manual `kubectl scale` → replica drift
- Manual `kubectl set image` → image tag drift
- Manual `kubectl edit` → annotation/label drift
- ArgoCD auto-sync disabled → all drift

### Output Format

```
## Kustomize Overlay Diff: <component>

### Overlay Comparison (dev vs staging vs prod)
| Field | Base | Dev | Staging | Prod | Drift? |
|-------|------|-----|---------|------|--------|
| namespace | - | fawkes-dev | fawkes-staging | fawkes | - |
| replicas | 1 | 1 | 2 | 3 | - |
| image.tag | latest | latest | rc-1 | v1.2.3 | - |
| resources.memory | 256Mi | 256Mi | 512Mi | 1Gi | - |

### Patches by Overlay
| Overlay | Patch File | Target | Type | Status |
|---------|------------|--------|------|--------|
| dev | patch-replicas.yaml | Deployment/app | StrategicMerge | ✓ |

### Live Drift (prod)
```diff
- replicas: 3
+ replicas: 5  # MANUAL CHANGE NOT IN GIT
```

### Recommendations

- Enable ArgoCD auto-sync + prune
- Add `kubectl diff` to CI for each overlay
- Use `kustomize cfg cat` to validate patches
```
```

## Process

1. Read the base and every overlay's kustomization.yaml, as in "Prompt Template".
2. Build and diff the overlays pairwise, following the numbered "Workflow".
3. Report in the "Output Format" and suggest patches to align them.

## Workflow

1. Read base + all overlay kustomization.yaml
2. Run `kustomize build` for each overlay
3. Diff pairwise (dev vs staging, staging vs prod)
4. If cluster access: `kustomize build overlay | kubectl diff -f -`
5. Report differences in table format
6. Suggest patches to align overlays

## Example Usage

```
/kustomize-overlay-diff platform/apps/backstage/
/kustomize-overlay-diff --live --overlay prod platform/apps/tekton/
/kustomize-overlay-diff --matrix  # all pairwise comparisons
```
