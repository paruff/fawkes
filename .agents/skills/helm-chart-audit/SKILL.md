---
name: helm-chart-audit
description: "Audit Helm charts for correctness, security and platform compliance across values, Chart.yaml, dependencies and rendered templates"
when_to_use:
- reviewing a Helm chart before release
- debugging a helm template failure
- validating chart values against values.schema.json
- checking chart dependency freshness and platform standards
when_not_to_use:
- reviewing the Argo CD Application that deploys the chart (use argocd-app-review)
- comparing Kustomize overlays (use kustomize-overlay-diff)
inputs:
  chart:
    type: path
    description: chart directory containing Chart.yaml
  values:
    type: path
    description: optional values file to render with
outputs:
  audit:
    type: markdown
    description: findings with file and line references, by severity
escalation: If the path has no Chart.yaml, or helm lint or helm template cannot run, stop and report which step failed instead of guessing at the rendered output
---

# Skill: helm-chart-audit

## Purpose

Audit Helm charts for correctness, security, and platform compliance. Validates values.yaml, Chart.yaml, dependencies, templates, and template rendering.

## When to Use

- Reviewing Helm chart before release
- Debugging `helm template` failures
- Validating values against schema
- Checking dependency freshness
- Ensuring platform standards (labels, annotations, probes, resources)

## Capabilities

1. **Chart Structure** — Chart.yaml, values.yaml, templates/, charts/, README.md
2. **Values Validation** — `helm lint`, values.schema.json validation
3. **Template Rendering** — `helm template` with values, check for undefined variables
4. **Dependency Check** — `helm dependency list`, version freshness, lock file
5. **Platform Compliance** — Required labels, annotations, probes, resources, securityContext
6. **Security** — No privileged containers, runAsNonRoot, readOnlyRootFilesystem, capabilities

## MCP Tools Used

- `kubernetes` (mcp-server-kubernetes): `helm_template`, `helm_lint`, `helm_dependency_list`

## Prompt Template

```
You are a Helm chart auditor. Analyze the chart at <path>:

### Chart Metadata (Chart.yaml)
- [ ] name, version, appVersion, description, maintainers
- [ ] apiVersion: v2
- [ ] keywords, sources, icon
- [ ] annotations: category, license

### Values (values.yaml)
- [ ] All required values documented with comments
- [ ] No hardcoded secrets (use ExistingSecret or sealed-secrets)
- [ ] Resource limits/requests defined for all containers
- [ ] Probes: livenessProbe, readinessProbe, startupProbe
- [ ] SecurityContext: runAsNonRoot, readOnlyRootFilesystem, capabilities.drop=[ALL]
- [ ] Labels: app.kubernetes.io/* standard labels
- [ ] Annotations: checksum/config, prometheus.io/scrape

### Templates
- [ ] `_helpers.tpl` defines common labels, names, selectors
- [ ] No raw YAML in templates (use helpers)
- [ ] Conditionals: `{{- if .Values.feature.enabled }}`
- [ ] Loops: `{{- range .Values.items }}`
- [ ] No `{{ .Values.x }}` without default or required check

### Dependencies (Chart.lock, Chart.yaml dependencies)
- [ ] All dependencies in Chart.lock match Chart.yaml
- [ ] Versions pinned (no `*`, `latest`)
- [ ] `helm dependency list` shows all up-to-date

### Platform Standards (fawkes)
- [ ] ServiceMonitor created if `.Values.metrics.enabled`
- [ ] PodDisruptionBudget for HA workloads
- [ ] NetworkPolicy if `.Values.networkPolicy.enabled`
- [ ] HPA if `.Values.autoscaling.enabled`
- [ ] Ingress with TLS if `.Values.ingress.enabled`
- [ ] ServiceAccount with minimal RBAC

### Render Test
```bash
helm template test-release ./chart -f values.yaml --debug
```
- [ ] Renders without errors
- [ ] All resources have `app.kubernetes.io/managed-by: Helm`
- [ ] No `null` or `<no value>` in output

### Security Scan

- [ ] `trivy fs --scanners vuln,secret,misconfig ./chart`
- [ ] No `privileged: true`
- [ ] No `hostNetwork: true`, `hostPID: true`, `hostIPC: true`
- [ ] No `capabilities.add` without justification
```

## Process

1. Read Chart.yaml, values.yaml and templates/, then run the checks in "Prompt Template".
2. Run the tools under "MCP Tools Used" as the numbered "Workflow" orders them.
3. Report in the "Output Format" with file and line references.

## Workflow
1. Read Chart.yaml, values.yaml, templates/
2. Run `helm lint` + `helm template`
3. Validate against values.schema.json if exists
4. Check dependencies with `helm dependency list`
5. Run security checks (privileged, root, capabilities)
6. Verify platform labels/annotations/probes
7. Report findings with file:line references

## Output Format
```

## Helm Chart Audit: <chart-name>

### Chart Metadata

- Version: <version> | AppVersion: <appVersion>

### ERRORS (helm lint fails)

- templates/deployment.yaml:42: undefined variable .Values.image.tag

### WARNINGS

- values.yaml: No resources.limits.memory set
- Chart.yaml: Missing maintainers

### PLATFORM COMPLIANCE

- [ ] Labels: app.kubernetes.io/* (PASS)
- [ ] Probes: liveness/readiness (FAIL - missing readiness)
- [ ] SecurityContext: runAsNonRoot (PASS)
- [ ] ServiceMonitor: (PASS)
- [ ] NetworkPolicy: (WARN - not defined)

### DEPENDENCIES

| Name | Version | Latest | Status |
|------|---------|--------|--------|
| redis | 18.0.0 | 19.2.0 | UPDATE |

### SUGGESTED FIXES

```yaml
# values.yaml patch
resources:
  limits:
    memory: "512Mi"
```
```

## Example Usage
```
/helm-chart-audit platform/apps/backstage/
/helm-chart-audit --render --values platform/apps/backstage/values.yaml
/helm-chart-audit --deps --security
```
