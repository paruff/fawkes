# Plan: the PR preview Task's kubectl image

Part of #2385 (pipeline task images). `platform/apps/tekton/pr-preview-environment-task.yaml` runs its
`deploy-preview` and `delete-namespace` steps on `docker.io/bitnami/kubectl:1.31.2`. Bitnami removed its versioned
tags from Docker Hub: on 2026-12-20 the Hub API returns 404 for `bitnami/kubectl:1.31.2`, and the tag survives only
under `bitnamilegacy/`. A node that has not cached the image cannot pull it, and kubectl 1.31 is past end of life.

Both steps move to `docker.io/alpine/k8s:1.37.4` pinned by the same digest as `prune-runs.yaml` and
`sync-check.yaml`, running as user 65532 like those, with `HOME=/tmp` so kubectl can write its cache. The scripts are
`#!/bin/sh` and use only `kubectl`, so they run unchanged.

Out of scope: `platform/bootstrap/reconcile-bootstrap-job.yaml` still names `bitnami/kubectl:1.31.2`, but no
kustomization includes it, so nothing deploys it. The other pins in #2385 follow in their own PRs.

## Verification Strategy

- `tests/unit/test_preview_kubectl_image.py`: red before (3 of 4 failed), green after. Negative control: putting the
  Bitnami image back in one step fails 2 of them.
- `kubectl kustomize platform/apps/tekton` renders, and kubeconform accepts the Task.
- Not verified: a preview run on the cluster. After merge, a pull request preview creates and deletes
  `fawkes-pr-<n>` with this image.
