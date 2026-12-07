# Intent: Remove Stale Jenkins References After Tekton Migration

## Problem

ADR-036 retired Jenkins in favor of Tekton (ADR-004 superseded). The `platform/apps/jenkins/` directory was deleted in PR #2312, but ~197 files outside `docs/adr/`, `docs/archive/`, `CHANGELOG.md`, and `data/issues/` still referenced Jenkins — in validators, tests, dashboards, docs, templates, and scripts.

## Goal

Replace all live Jenkins references with Tekton equivalents so that:
- No test, validator, or alert asserts a Jenkins component
- Dashboards show Tekton CI health (controller status, PipelineRun duration)
- `git grep -il jenkins` outside exclusions lists only intentional historical mentions
- `pre-commit run --all-files` passes

## Scope

- Scripts/validators: repoint AT-E1-004 to `validate-golden-path-pipeline.sh`, drop Jenkins-only validators
- Platform: update Grafana/Prometheus dashboards to show Tekton controller health and PipelineRun P95 duration
- DataHub ingestion: rename `github-jenkins.yaml` → `github.yaml`, remove dead Jenkins recipe
- Templates: golden-path service templates reference Tekton CI/CD
- Services: anomaly detection, feedback/friction tools reference Tekton
- Docs: how-to guides, playbooks, references, patterns updated
- Infra: Terraform comments/docs reference Tekton sidecars
- .github/: issue templates and labels reference Tekton CI/CD
