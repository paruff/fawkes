---
name: golden-path-template
description: "Scaffold a new service from the Fawkes golden-path template: Backstage, Tekton, ArgoCD, Helm, ServiceMonitor and docs"
---

# Skill: golden-path-template

## Purpose

Scaffold new services from the Fawkes golden-path template. Generates Backstage component.yaml, Tekton pipeline, ArgoCD Application, Helm chart, ServiceMonitor, and documentation.

## When to Use

- Creating a new microservice
- Onboarding a team to the platform
- Standardizing service structure across org
- Migrating legacy services to golden path

## Capabilities

1. **Template Discovery** — Read golden-path templates from `platform/apps/golden-paths/` and `templates/`
2. **Parameter Injection** — Service name, owner, repo, language, framework, ports, dependencies
3. **Multi-file Generation** — Component.yaml, Pipeline, Application, Chart, ServiceMonitor, README
4. **Git Integration** — Create repo, push initial commit, configure branch protection
5. **Platform Registration** — Register in Backstage, ArgoCD, configure secrets

## Template Sources

- `templates/backstage-component.yaml` — Backstage Component entity
- `templates/tekton-pipeline.yaml` — Tekton Pipeline (fetch, build, test, deploy)
- `templates/argocd-application.yaml` — ArgoCD Application (dev/staging/prod overlays)
- `templates/helm-chart/` — Helm chart with values.yaml, templates/
- `templates/servicemonitor.yaml` — Prometheus ServiceMonitor
- `platform/apps/golden-paths/` — Reference implementations

## MCP Tools Used

- `kubernetes` (mcp-server-kubernetes): Apply manifests, create secrets
- `argocd-mcp`: Create/sync Application
- `github` (if available): Create repo, branch protection
- `backstage` (if available): Register component

## Prompt Template

```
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

### Generated Files

```
payment-service/
├── catalog-info.yaml              # Backstage Component
├── .tekton/
│   └── pipeline.yaml              # Tekton Pipeline
├── charts/
│   └── payment-service/
│       ├── Chart.yaml
│       ├── values.yaml
│       ├── values-dev.yaml
│       ├── values-staging.yaml
│       ├── values-prod.yaml
│       └── templates/
│           ├── deployment.yaml
│           ├── service.yaml
│           ├── ingress.yaml
│           ├── servicemonitor.yaml
│           ├── pdb.yaml
│           └── networkpolicy.yaml
├── argocd/
│   ├── base/
│   │   ├── kustomization.yaml
│   │   └── application.yaml
│   └── overlays/
│       ├── dev/
│       ├── staging/
│       └── prod/
├── .github/
│   └── workflows/
│       └── ci.yaml
├── Dockerfile
├── README.md
└── .gitignore
```

### Template Variables

| Variable | Source | Example |
|----------|--------|---------|
| `{{SERVICE_NAME}}` | input | payment-service |
| `{{DISPLAY_NAME}}` | input | Payment Service |
| `{{OWNER}}` | input | team-platform |
| `{{REPO_URL}}` | input | github.com/acme/payment-service |
| `{{LANGUAGE}}` | input | python |
| `{{FRAMEWORK}}` | input | fastapi |
| `{{PORT}}` | input | 8080 |
| `{{HEALTH_PATH}}` | input | /health |
| `{{DEPENDENCIES}}` | input | postgresql,redis |
| `{{NAMESPACE_DEV}}` | derived | fawkes-dev |
| `{{NAMESPACE_STAGING}}` | derived | fawkes-staging |
| `{{NAMESPACE_PROD}}` | derived | fawkes |
| `{{ARGOCD_PROJECT}}` | constant | fawkes |

### Platform Standards Enforced

- [ ] Labels: app.kubernetes.io/name, instance, version, managed-by, component
- [ ] Annotations: argocd.argoproj.io/sync-wave, checksum/config
- [ ] Probes: liveness (/health), readiness (/ready), startup
- [ ] Resources: requests/limits (cpu: 100m/500m, memory: 128Mi/512Mi)
- [ ] SecurityContext: runAsNonRoot: true, readOnlyRootFilesystem: true, drop: [ALL]
- [ ] ServiceMonitor: port metrics, path /metrics, interval 30s
- [ ] PDB: minAvailable 50% (prod), 1 (dev)
- [ ] NetworkPolicy: deny-all ingress, allow egress to deps
- [ ] ArgoCD: auto-sync, prune, self-heal, sync-wave

### Workflow

1. Collect input parameters (interactive or from file). Validate before rendering: `name`, `owner` match `^[a-z0-9]([-a-z0-9]*[a-z0-9])?$`; `port` is 1-65535; `environment` is `dev|staging|prod`; `repo` is `github.com/<org>/<name>`. On any mismatch, stop and report the field; render nothing.
2. Read template files from `templates/` and `platform/apps/golden-paths/`
3. Render each template with parameters
4. Write files to target directory
5. Initialize git repo, commit
6. Create GitHub repo (if gh CLI available)
7. Push to GitHub, configure branch protection
8. Apply ArgoCD Application (dev overlay)
9. Register in Backstage (catalog-info.yaml)
10. Output next steps for developer

### Output Format

```
## Golden Path Scaffold: payment-service

### Generated
- catalog-info.yaml → Backstage component
- .tekton/pipeline.yaml → Tekton pipeline
- charts/payment-service/ → Helm chart (4 env values)
- argocd/overlays/dev|staging|prod/ → ArgoCD apps
- .github/workflows/ci.yaml → CI pipeline

### Next Steps
1. cd payment-service
2. Review generated files
3. git push origin main
4. ArgoCD will sync dev overlay automatically
4. Visit Backstage → Components → payment-service
5. Configure secrets in OpenBao (see argocd/overlays/dev/externalsecret.yaml)
6. Run `/tekton-pipeline-debug` on first PipelineRun

### Platform Registration
- Backstage: Component registered (catalog-info.yaml)
- ArgoCD: Application created (dev overlay synced)
- OpenBao: ExternalSecret templates created
- Prometheus: ServiceMonitor will be picked up
- Grafana: Dashboard auto-provisioned from labels
```
```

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
