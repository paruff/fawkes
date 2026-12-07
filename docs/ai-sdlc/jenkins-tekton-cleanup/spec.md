# Spec: Jenkins→Tekton Reference Cleanup

## Changes by Layer

### Scripts & Validators

- `scripts/validate-at-e1-004.sh` → deleted; AT-E1-004 now runs `scripts/validate-golden-path-pipeline.sh`
- `scripts/validate-jcasc.py` → deleted (validated removed Jenkins manifests)
- `scripts/validate-at-e3-009.sh`: `validate_jenkins_pipeline` → `validate_tekton_pipeline` checking `lint-and-test` task
- `scripts/validate-plane-devsecops.sh`: drop `JENKINS_URL` param and help text
- `scripts/validate-at-e2-005.sh`, `scripts/validate-at-e3-005.sh`, `scripts/validate-plane-observability.sh`: wording updates
- `scripts/access-summary.sh`, `scripts/lib/common.sh`, `scripts/lib/summary.sh`: remove Jenkins namespace cleanup/echo
- `scripts/test-secrets-scanning-integration.sh`: repoint to Tekton/gitleaks/unit tests; fix `set -e` early-exit bug
- `scripts/README.md`: update validation script docs
- `scripts/github-issues-generator.sh`: comment update

### Platform Dashboards & Configs

- `platform/apps/grafana/dashboards/platform-components-health-dashboard.json` + Prometheus ConfigMap:
  - Add Tekton controller status panel (`up{job="tekton-pipelines-controller"}`)
  - Add Tekton PipelineRun duration P95 panel (`histogram_quantile(0.95, tekton_pipelines_controller_pipelinerun_duration_seconds_bucket)`)
- `platform/apps/grafana/dashboards/trivy-security-dashboard.json`: "Jenkins pipelines" → "Tekton pipelines"
- `platform/apps/grafana/README.md`, `platform/apps/grafana/dashboards/README.md`: update metric docs
- `platform/apps/tekton/README.md`: drop Phase 1 migration framing; Jenkins retired
- `platform/apps/README.md`, `platform/bootstrap/README.md`, `platform/apps/argocd/README.md`, `platform/apps/backstage/README.md`, `platform/apps/mattermost/README.md`, `platform/apps/sonarqube/README.md`, `platform/apps/trivy/README.md`: reference Tekton

### DataHub Ingestion

- `extensions/data-platform/datahub/ingestion/github-jenkins.yaml` → `github.yaml` (Jenkins recipe removed)
- `cronjob-git-ci-ingestion.yaml`: drop `jenkins.yaml` recipe, `JENKINS_USER`/`JENKINS_TOKEN` env, `datahub ingest -c /config/jenkins.yaml`
- `validate-ingestion.sh`, `README.md`: update recipe references

### Templates & Services

- `templates/golden-path-service/README.md`, `templates/java-service/skeleton/README.md`, `templates/nodejs-service/skeleton/README.md`: "Jenkins pipeline" → "Tekton PipelineRun"
- `services/anomaly-detection/`: metric names `jenkins_job_*` → `tekton_pipelinerun_*`
- `services/space-metrics/app/schemas.py`: "Jenkins builds" → "Tekton PipelineRuns"
- `services/feedback-*`, `services/friction-*`, `services/samples/`, `services/devex-survey-automation/`: wording updates

### Docs

- `docs/how-to/`: 13 files updated (secrets management, quality gates, debug buildpack, accessibility, component library, space metrics, design-to-code, etc.)
- `docs/playbooks/`: `continuous-discovery-workflow.md`, `dora-metrics-implementation.md`
- `docs/patterns/`: `continuous-delivery.md`, `index.md`
- `docs/reference/`: API, catalogue, config, glossary, index
- `docs/explanation/architecture/gitops-strategy.md`, `docs/explanation/idp/product-discovery-delivery-flow.md`
- `docs/observability/dora-metrics-guide.md`, `docs/observability/distributed-tracing.md`
- `docs/deployment/`: `README.md`, `backstage-postgresql.md`, `sonarqube-deployment.md`
- `docs/research/personas/`, `docs/research/templates/`: personas and templates

### Infra & CI

- `infra/aws/main.tf`, `infra/azure/dns.tf`: comment updates
- `infra/how-to.md`, `infra/checklist.md`, `infra/kubernetes/readme.md`, `infra/readme.md`: reference Tekton
- `env.example`: remove all `JENKINS_*` vars; `VAULT_K8S_ROLE=platform-service`; `MATTERMOST_WEBHOOK_URL` → tekton hook
- `.github/ISSUE_TEMPLATE/bug_report.yml`, `feature_request.yml`, `.github/labels.yml`: "CI/CD (Jenkins)" → "CI/CD (Tekton)"

## Files Intentionally Retaining Jenkins Mentions

- `RETIRED.md`: canonical retirement record
- `tests/unit/test_retired_manifests.py`: guard banning `jenkins` under `platform/`
- `tests/unit/test_templates_no_legacy_refs.py`: guard banning `Jenkinsfile` under `templates/`
- `scripts/validate-at-e3-009.sh:253`: "Jenkins was retired in favour of Tekton (ADR-036)"
- `tests/acceptance/README.md:340`: "Jenkins was retired in favour of Tekton (ADR-036)"
- ADR docs, `docs/archive/`, `CHANGELOG.md`, `data/issues/`
