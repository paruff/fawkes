# Plan: run Fawkes on arm64 nodes (D4ps_v6)

Traces to the Beta cluster work (uFawkes/fawkes#2353) and issue uFawkes/fawkes#3506, which holds the prices, the
running-image audit and the quota figures. It follows #3495, which moved the pools to `Standard_D4as_v6`
(`docs/ai-sdlc/aks-d4as-v6/plan.md`), so this is a second pool swap with the same safeguards.

## Facts this plan rests on

Checked 2026-12-25 against the registries, not the live cluster:

- `fawkes-dora-metrics`, `fawkes-space-metrics` and `smart-alerting` list `linux/amd64` only.
- Tekton task images: all list arm64 (alpine/git, alpine/k8s, trivy, gitleaks, cosign, curl, maven, node, python, the
  Paketo builder and run images, and Tekton itself) except `sonarsource/sonar-scanner-cli:12.5`, which is amd64 only.
- The `*-fawkes-path` images are built in the cluster by Buildpacks (`platform/apps/tekton/buildpacks-build-task.yaml`),
  which builds for the node it runs on. They are not multi-arch, and nothing pins the build to an architecture.
- Pins to amd64: dora-metrics, space-metrics, ingress-nginx's default backend, `services/smart-alerting/k8s/` and
  `templates/python-service/gitops-skeleton/`. The last two are not in the issue. The `*-fawkes-path-gitops` repos
  may carry the same pin; check them.
- Not checked: `registry.k8s.io` and `quay.io` images (blocked from the authoring session).

## Steps

Each PR is one step, under 400 lines, and edits this file's row.

| # | Step | Gate |
|---|------|------|
| 1 | Publish the three service images for amd64 and arm64: drop `platforms: linux/amd64` from their workflows and set up QEMU in the shared golden path. | Failing test first; after merge, all three tags list arm64 |
| 2 | Remove the amd64 pins from the three services, and replace `tests/unit/test_amd64_images_pinned.py`, which requires them. Only after step 1's image-tag PRs have merged: until then the deployed tags are amd64 only. | Deployed tags list arm64 |
| 3 | Turn off ingress-nginx's custom default backend; the controller answers unmatched requests with its own 404. Update the pin test and `validate.sh`, which looks for the backend's Service. | Owner approves the Application change |
| 4 | `sonar-scanner-cli`: a multi-arch image, or keep an amd64 pool for that step. | Owner decision |
| 5 | Add a one-node arm64 user pool **with a taint**, and run the step 2 services there with a toleration. Without the taint a golden-path build could land on it and publish an arm64 image that the amd64 nodes cannot run. | Quota raised; `terraform plan` shows only adds; second human reviewer |
| 6 | Golden-path services: rebuild on arm64 and drop their amd64 pins (GitOps repos and the template) together. Decide first whether any amd64 cluster (k3s-lan, ADR-041) still runs these images; if so they need a multi-arch build. | Owner decision; one service proven on the step 5 pool |
| 7 | Swap the pools to `Standard_D4ps_v6`: add beside, apply by hand, drain, remove, as in the D4as_v6 plan. | Second human reviewer; approval before old pools are removed |

Do not change the VM size in place in tfvars: the plan destroys the pool first.

## Risks

- **The publish scan covers one architecture.** Trivy and the SBOM attestation read the amd64 variant on an amd64
  runner, so an arm64-only finding would not fail the build. Both variants come from the same Dockerfile and pins.
- **Slower publish.** arm64 `RUN` steps are emulated. Locally the slowest image took 2 minutes, against the job's 15.
- **OpenBao restarts** in step 7. Never delete Secret `openbao/openbao-unseal-key` or OpenBao's volume.

## Verification Strategy

- Step 1: `tests/unit/test_golden_path_builds_arm64.py` was red with the amd64-only builds and is green after. Each
  image was built for arm64 under QEMU and passed `scripts/smoke-service-image.sh`. Those local builds left out
  `apk upgrade` (its package host was blocked), so the first run on `main` is the proof of the full build.
- After step 1 merges: `docker buildx imagetools inspect` on each new tag lists `linux/amd64` and `linux/arm64`.
- Steps 2 and 3: unit tests, and Argo CD shows the apps Synced and Healthy.
- Step 5: the services run Ready on the arm64 node.
- Step 7: every node is arm64, all apps are Synced and Healthy, OpenBao is unsealed, and a rerun of the audit shows
  every running image lists arm64 or is a recorded exception. `golden-path-verification` is green, run linked on #3506.
