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
| 3 | Turn off ingress-nginx's custom default backend; the controller answers unmatched requests with its own 404. Update the pin test, the smoke test and `validate.sh`, which look for the backend. | Owner approved 2026-12-26 |
| 4 | Run the Sonar scan on a multi-arch image (owner decision 2026-12-26). SonarSource publishes no arm64 image under any tag, so run its Java scanner, pinned and checksummed, in the multi-arch Maven image the pipeline already uses. | `golden-path-verification` green for all three languages |
| 5 | Add a one-node arm64 user pool **with a taint**, and run the step 2 services there with a toleration. Without the taint a golden-path build could land on it and publish an arm64 image that the amd64 nodes cannot run. | Quota raised; `terraform plan` shows only adds; second human reviewer |
| 6 | Golden-path services: build for amd64 **and** arm64 (owner decision 2026-12-26), then drop their amd64 pins (GitOps repos and the template). Buildpacks builds only for the node it runs on, so this needs one build per architecture and an index that joins them. | The step 5 pool exists; one service runs on both architectures |
| 7 | Swap the pools to `Standard_D4ps_v6`: add beside, apply by hand, drain, remove, as in the D4as_v6 plan. Add the amd64 build pool (below). | Second human reviewer; approval before old pools are removed |

Do not change the VM size in place in tfvars: the plan destroys the pool first.

**Where the amd64 build runs** (owner decision 2026-12-26). Builds stay in Tekton. When the main pools move to arm64, a
small tainted amd64 user pool that scales to zero stays for the amd64 build, as a recorded exception to the issue's
"every node is arm64". The pipeline's source volume attaches to one node at a time, so the two builds cannot share it:
each needs its own copy of the source.

## Risks

- **The publish scan covers one architecture.** Trivy and the SBOM attestation read the amd64 variant on an amd64
  runner, so an arm64-only finding would not fail the build. Both variants come from the same Dockerfile and pins.
- **Slower publish.** arm64 `RUN` steps are emulated. Locally the slowest image took 2 minutes, against the job's 15.
- **The scan downloads its scanner on every run** (step 4). Maven Central answered 429 (rate limited) through every
  retry in one of two trial runs from the shared authoring network. The step then fails, which stops the pipeline. If
  that happens on AKS, publish our own multi-arch scanner image instead.
- **OpenBao restarts** in step 7. Never delete Secret `openbao/openbao-unseal-key` or OpenBao's volume.

## Verification Strategy

- Step 1: `tests/unit/test_golden_path_builds_arm64.py` was red with the amd64-only builds and is green after. Each
  image was built for arm64 under QEMU and passed `scripts/smoke-service-image.sh`. Those local builds left out
  `apk upgrade` (its package host was blocked), so the first run on `main` is the proof of the full build.
- After step 1 merges: `docker buildx imagetools inspect` on each new tag lists `linux/amd64` and `linux/arm64`.
- Steps 2 and 3: unit tests, and Argo CD shows the apps Synced and Healthy.
- Step 3: with the Application's values, chart 4.15.1 renders without the backend's Deployment, Service and
  ServiceAccount and without the controller's `--default-backend-service` flag; nothing else changes. After merge, an
  unknown host gets a 404 from the controller. `values.yaml` and `values-azure.yaml`, used only for manual installs,
  still turn the backend on.
- Step 4: `tests/unit/test_sonar_scan_multi_arch.py` was red first. The step's script ran on emulated arm64 as user
  1000 up to its first call to SonarCloud, which the authoring session cannot reach. The amd64 trial stopped at the 429
  above, so no full scan has run on either architecture. JavaScript analysis needs a Node.js runtime, which this image
  lacks: check that the nodejs leg gets one from the analyzer.
- Step 5: the services run Ready on the arm64 node.
- Step 7: every node outside the amd64 build pool is arm64, that pool is at zero nodes between builds, all apps are Synced and Healthy, OpenBao is unsealed, and a rerun of the audit shows
  every running image lists arm64 or is a recorded exception. `golden-path-verification` is green, run linked on #3506.
