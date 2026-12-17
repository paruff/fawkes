# Plan: undo the busybox shell image swap (#3218)

Traces to pipeline images #3116, goal #3054 (AC-BETA-06) and epic #1805.

PR #3218 (merged 2026-12-17) replaced Tekton's shell image, `cgr.dev/chainguard/busybox@sha256:19f02276…` (pinned
upstream in 2022, 65 high or critical findings), with Docker's official `busybox` 1.38.0 by digest. The official
image runs as root. The vendored Tekton v1.18.0 release sets `set-security-context: "true"`, which gives the
containers Tekton injects, including `place-scripts`, `runAsNonRoot: true`. Kubernetes then refused them: a
PipelineRun on fawkes-dev-aks on 2026-12-17 failed with "container has runAsNonRoot and image will run as root"
on `place-scripts`. Every TaskRun with a `script:` uses the shell image, so every golden-path run is affected.

## Change

Revert the kustomize patch, so the controller goes back to upstream's shell image, which runs as a non-root user.
The 65 findings come back with it; #3116 stays open for them.

## Verification Strategy

- `tests/unit/test_tekton_shell_image.py` now checks that `set-security-context` is on, that the vendored
  controller keeps upstream's shell image, and that no patch swaps in a busybox image that runs as root. Its
  last test fails on main (with #3218's patch) and passes on this branch.
- After merge: Argo CD shows the `tekton` app Synced and Healthy, the controller rolls out with upstream's
  argument, and a `golden-path-verification` run, or the Buildpacks proof run, gets past `place-scripts`.

## Next

Pick a shell image that is current and runs as a numeric non-root user, and prove it with one TaskRun before it
merges. Unverified candidates: a current Chainguard busybox digest (`cgr.dev` was not reachable from this
session) or a distroless `debug-nonroot` image.
