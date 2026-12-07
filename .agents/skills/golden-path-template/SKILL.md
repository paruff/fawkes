---
name: golden-path-template
description: "Scaffold a new service from the Fawkes golden-path template: Backstage, Tekton, ArgoCD, Helm, ServiceMonitor and docs"
when_to_use:
- creating a new service from the golden-path template
- onboarding a team to the platform
when_not_to_use:
- editing an existing service's manifests (use kubernetes-manifests)
- adding a Helm chart audit (use helm-chart-audit)
inputs:
  service:
    type: object
    description: name, owner, repo, language, port, environment
outputs:
  scaffold:
    type: files
    description: Generated service repo from templates/python-service/skeleton
escalation: If name, owner, port, environment or repo fail validation, stop, name the field and render nothing
---

# Skill: golden-path-template

## Purpose

Scaffold new services from the Fawkes golden-path template. Generates Backstage component.yaml, Tekton pipeline, ArgoCD Application, Helm chart, ServiceMonitor, and documentation.

## Template Sources

- [`templates/python-service/`](../../../templates/python-service/) — Backstage `template.yaml` and `skeleton/` (catalog-info, Tekton pipeline, k8s, score.yaml, docs, CI workflow); kept in sync with the reference by `tests/unit/test_python_template_matches_reference.py`
- [`templates/golden-path-service/`](../../../templates/golden-path-service/) — SCORE workload and k8s reference manifests
- `platform/apps/golden-paths/<name>/config.yaml` — per-path onboarding config

## MCP Tools Used

- `kubernetes` (mcp-server-kubernetes): Apply manifests, create secrets
- `argocd-mcp`: Create/sync Application
- `github` (if available): Create repo, branch protection
- `backstage` (if available): Register component

## Process

1. Collect input parameters (interactive or from file). Validate before rendering: `name`, `owner` match `^[a-z0-9]([-a-z0-9]*[a-z0-9])?$`; `port` is 1-65535; `environment` is `dev|staging|prod`; `repo` is `github.com/<org>/<name>`. On any mismatch, stop and report the field; render nothing.
2. Read `templates/python-service/` (`template.yaml` and `skeleton/`), see Template Sources
3. Render each template with parameters
4. Write files to target directory
5. Initialize git repo, commit
6. Create GitHub repo (if gh CLI available)
7. Push to GitHub, configure branch protection
8. Apply ArgoCD Application (dev overlay)
9. Register in Backstage (catalog-info.yaml)
10. Output next steps for developer

## Prompt Template

````
You are a golden-path scaffolder. Generate a new service from templates:

### Input Parameters
```yaml
service:
  name: "payment-service"
  displayName: "Payment Service"
  description: "Handles payment processing and refunds"
  owner: "team-platform"
  repo: "github.com/acme/payment-service"
  language: "python"
  framework: "fastapi"
  port: 8080
  healthPath: "/health"
  dependencies:
    - "postgresql"
    - "redis"
  environment: "dev"  # dev/staging/prod
```

### Generated Files and Variables

The skeleton under `templates/python-service/skeleton/` is the single source of truth for the generated
file tree and the `${{ values.* }}` variables (`name`, `owner`, `description`, `port`, `version`,
`imageTag`, `repoUrl`). Do not restate them here. Inputs outside those (language, framework,
healthPath, dependencies) are not used by the python skeleton; report gaps instead of inventing files.

### Platform Standards Enforced

Checked against the skeleton; items it does not ship (PDB, NetworkPolicy, ServiceMonitor) are reported as gaps.

- [ ] Labels: app.kubernetes.io/name, instance, version, managed-by, component
- [ ] Annotations: argocd.argoproj.io/sync-wave, checksum/config
- [ ] Probes: liveness (/health), readiness (/ready), startup
- [ ] Resources: requests/limits (cpu: 100m/500m, memory: 128Mi/512Mi)
- [ ] SecurityContext: runAsNonRoot: true, readOnlyRootFilesystem: true, drop: [ALL]
- [ ] ServiceMonitor: port metrics, path /metrics, interval 30s
- [ ] PDB: minAvailable 50% (prod), 1 (dev)
- [ ] NetworkPolicy: deny-all ingress, allow egress to deps
- [ ] ArgoCD: auto-sync, prune, self-heal, sync-wave

### Output Format

```
## Golden Path Scaffold: payment-service

### Generated
- every file in `templates/python-service/skeleton/`, rendered with the input values

### Next Steps
1. cd payment-service
2. Review generated files
3. git push origin main
4. ArgoCD will sync the dev overlay once the golden-path config PR is merged
5. Visit Backstage → Components → payment-service
6. Configure secrets in OpenBao
7. Run `/tekton-pipeline-debug` on first PipelineRun

### Platform Registration
- Backstage: Component registered (catalog-info.yaml)
- ArgoCD: Application created once the golden-path config PR is merged
- OpenBao / Prometheus: only what the skeleton ships (check `skeleton/k8s/`)
- Grafana: Dashboard auto-provisioned from labels
````

## Example Usage

```
/golden-path-template --interactive
/golden-path-template --file new-service.yaml
/golden-path-template --name payment-service --owner team-platform --lang python --framework fastapi
```

## Preflight before a golden-path change (#2354)

List what the whole path needs before editing anything, and ask for the human steps up front:

- **Credentials:** the GitHub token Backstage publishes with (`backstage-github-credentials`: repo create, Contents, Workflows, Webhooks write) and the pipeline's `tekton-gitops-github-token` (access to every `*-gitops` repo).
- **Visibility:** scaffolded repos and their ghcr packages are public (the pipeline clones and scans anonymously).
- **Naming:** `paruff/<name>-fawkes-path`; the gitops repo is `<name>-fawkes-path-gitops` and never triggers a build.
- **Onboarding:** a `platform/apps/golden-paths/<name>/config.yaml` PR (human review).

Template rules learned the hard way:

- Pass `repoUrl: ${{ parameters.repoUrl }}` in the `fetch:template` values; the skeleton needs it.
- Do not set `allowedHosts` on `publish:github` (rejected); it belongs on the `RepoUrlPicker`.
- API scaffolds skip form defaults: every defaulted parameter used in a step needs `| default(...)`.
- `catalog:register` fails inside a task with the restricted static token until sign-in (#2190); register the entry through the catalog API.
- The skeleton is excluded from the repo's ruff hooks (placeholders do not parse), so its tests must render it first.
