# Plan: Jenkins→Tekton Reference Cleanup (#2645)

## Implementation Order

1. **Validators & Tests** (scripts/, tests/) — must pass before dashboards/docs
2. **Dashboards & Alerts** (platform/apps/grafana/, platform/apps/prometheus/)
3. **DataHub Ingestion** (extensions/data-platform/datahub/ingestion/)
4. **Platform READMEs** (platform/apps/*/, platform/bootstrap/)
5. **Templates & Services** (templates/, services/)
6. **Docs** (docs/how-to/, docs/playbooks/, docs/reference/, docs/explanation/, docs/deployment/, docs/research/, docs/patterns/, docs/observability/)
7. **Infra & CI** (infra/, env.example, .github/)

## Verification Strategy

- [ ] `bash -n` passes on all modified shell scripts
- [ ] `python -m pytest tests/unit/test_version_pins.py tests/unit/test_retired_manifests.py tests/unit/test_templates_no_legacy_refs.py tests/unit/test_pipeline_scans_for_secrets.py tests/unit/test_secrets_scanning_wiring.py -q` — 31 tests pass
- [ ] `./scripts/test-secrets-scanning-integration.sh` — 16/16 tests pass
- [ ] `./tests/integration/test-validation-scripts.sh` — all validation script checks pass
- [ ] `make validate-at-e1-004` runs `validate-golden-path-pipeline.sh` (Tekton) without error
- [ ] Grafana dashboard JSON and Prometheus ConfigMap are valid JSON/YAML with matching panel counts (24)
- [ ] Tekton controller status panel queries `up{job="tekton-pipelines-controller"}`
- [ ] Tekton PipelineRun duration panel queries `histogram_quantile(0.95, sum by (le, pipeline) (rate(tekton_pipelines_controller_pipelinerun_duration_seconds_bucket{status="success"}[5m])))`
- [ ] `git grep -il jenkins -- . ':!docs/adr' ':!docs/archive' ':!CHANGELOG.md' ':!data/issues'` lists only intentional historical mentions (RETIRED.md, test guards, ADR refs, "replaced by Tekton" notes)
- [ ] `pre-commit run --all-files` passes

## Acceptance Criteria

- `git grep -il jenkins` outside `docs/adr`, `docs/archive`, `CHANGELOG.md`, `data/issues` lists only intentional mentions
- No test, validator, or alert asserts a Jenkins component
- Dashboards show Tekton CI health (controller status + PipelineRun P95 duration)
- `pre-commit run --all-files` passes

## Rollback

If verification fails, revert the commit and re-apply in smaller batches per layer.
