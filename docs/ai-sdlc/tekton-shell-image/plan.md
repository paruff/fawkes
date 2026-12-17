# Plan: replace Tekton's 2022 shell image with busybox 1.38.0

Traces to pipeline images #3116, goal #3054 (AC-BETA-06) and epic #1805. The owner approved the #3116 version
bumps on 2026-12-15 (option C) and asked on 2026-12-17 to work through #3116.

`cgr.dev/chainguard/busybox@sha256:19f02276…` had 65 high or critical findings, all with a fix, 4 critical (scanned
on fawkes-dev-aks 2026-12-15, #3116). It is not ours: the Tekton Pipelines release we vendor passes it to the
controller as `-shell-image`, the image that sets up every TaskRun's scripts, and upstream comments it as pinned
"as of April 14 2022". Tekton v1.19.0's release.yaml has the same digest (downloaded 2026-12-17), so upgrading
Tekton would not fix it.

## Change

A kustomize JSON patch on the `tekton-pipelines-controller` Deployment replaces argument 9 with
`docker.io/library/busybox@sha256:850f8d5d…` (busybox 1.38.0, pushed 2026-12-15, checked 2026-12-17). Two `test`
ops first check that argument 8 is `-shell-image` and argument 9 is the old digest, so a new Tekton release that
moves or changes them makes the build fail instead of patching the wrong argument. The vendored release file is
not edited.

Why Docker's official busybox and not a current Chainguard digest: `cgr.dev` was not reachable from the authoring
session, and the official image is versioned, runs as root (upstream's comment says the shell image must allow
root to write to PVCs) and is what Tekton used before 2022. By digest only, because upstream says a tag breaks
cri-o.

Caveat for the scan: the official busybox image has no package database, so Trivy may report no findings because
it cannot see packages, not only because there are none. The busybox version itself (1.38.0) is the newest.

## Verification Strategy

- `tests/unit/test_tekton_shell_image.py::test_patch_checks_the_argument_before_replacing_it` failed before the
  patch and passes after; `test_patch_indexes_match_the_vendored_release` pins the argument positions to the
  vendored v1.18.0 file. `test_rendered_controller_uses_the_new_shell_image` renders with `kubectl kustomize`
  and was skipped locally (no kubectl); it runs where kubectl is installed.
- After merge: Argo CD shows the `tekton` app Synced and Healthy and the controller rolled out with the new
  argument; a `golden-path-verification` run is green for python, java and nodejs-fawkes-path (every TaskRun
  with a `script:` uses the shell image); `scripts/aks-image-findings.sh` shows the busybox digest with no
  fixable high or critical finding.
