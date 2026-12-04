# Plan: Add Bootstrap Reconciliation CronJob and VPA Workloads

## Context

- **KL-14**: `platform/bootstrap/` is not self-healing - changes require manual `kubectl apply -k platform/bootstrap`
- **KL-21**: VPA addon enabled cluster-wide but zero workloads opted in - no rightsizing data collected

## Changes

- `platform/bootstrap/reconcile-bootstrap-job.yaml`: New CronJob running every 15 minutes to detect drift between live ArgoCD Applications and git source for bootstrap Applications
- `platform/apps/vpa-workloads.yaml`: 6 VerticalPodAutoscaler objects (updateMode: "Off" - recommend only) for:
  - python-fawkes-path (Rollout)
  - space-metrics (Deployment)
  - prometheus (Prometheus)
  - grafana (Deployment)
  - argocd-server (Deployment)
  - argocd-repo-server (Deployment)
- `platform/bootstrap/reconcile-bootstrap-job.yaml`: kubectl image pinned to 1.31.2 (matching pr-preview-environment-task.yaml)

## Verification Strategy

- [ ] CronJob `reconcile-bootstrap` runs every 15 minutes in argocd namespace
- [ ] CronJob detects drift when bootstrap Applications are OutOfSync or Degraded
- [ ] CronJob exits with non-zero code on drift (triggers alerting)
- [ ] 6 VPA objects created in correct namespaces with `updateMode: "Off"`
- [ ] VPA objects target correct resources (Rollout/Deployment/Prometheus)
- [ ] VPA resource policies have appropriate min/max limits
- [ ] kubectl image version 1.31.2 matches pr-preview-environment-task.yaml
- [ ] `pre-commit run --all-files` passes
- [ ] `kubeconform` validates new manifests

## Acceptance Criteria

- New CronJob manifests pass kubeconform validation
- VPA manifests pass kubeconform validation
- CronJob uses correct service account (argocd-application-controller)
- VPA objects use `updateMode: "Off"` (recommend-only, never auto-mutate)
- `pre-commit run --all-files` passes
- `kubeconform` validates all new manifests
