# Plan: replace kaniko with Cloud Native Buildpacks in the golden paths

Traces to #3116 (pipeline tool images) and #2385 (kaniko is archived), goal #3054 (AC-BETA-06, no high or critical
finding in a deployed image) and epic #1805. Google archived kaniko in 2025, so `gcr.io/kaniko-project/executor:v1.23.2`
gets no more fixes. On 2026-12-17 the owner chose Cloud Native Buildpacks (Paketo) over a self-built kaniko fork,
Buildah, or a dated acceptance. This matches `docs/explanation/containers/buildpacks-philosophy.md`.

## Approach

Small draft PRs, one language proven end to end before the next. The golden path keeps building with kaniko until the
switch PR for that language merges, so nothing live changes before then.

1. **This PR:** add the standalone Tekton Task `buildpacks-build` (`platform/apps/tekton/buildpacks-build-task.yaml`).
   It runs the lifecycle `creator` in the Paketo Ubuntu Noble builder, pushes the image and returns its digest, the
   same contract as the kaniko `build-and-push` task. Argo CD syncs it into `fawkes`; no Pipeline uses it yet.
2. **Python:** add a `Procfile` to `templates/python-service/skeleton` and to `paruff/python-fawkes-path` (start
   command `uvicorn app.main:app` on the service's port), and point the golden path's Python build at the Task.
   Drop the Python Dockerfile from the skeleton.
3. **Node.js:** `package.json` already has `"start": "node src/index.js"`; switch the build, move
   `OTEL_SERVICE_NAME` from the Dockerfile into the Deployment.
4. **Java:** switch the build; replace the OpenTelemetry Java agent the Dockerfile downloads (see breaks below).
5. **Clean-up:** remove the kaniko image, its pin and exception entries, and the `Dockerfile` from each skeleton;
   update `docs/ai-sdlc/version-currency/inventory.md`.

Ahead of the switches, the first #3220 draft PR adds the Python skeleton `Procfile` and the Node.js
`OTEL_SERVICE_NAME` Deployment variable. Kaniko ignores both, so no build changes; they are tested by
`tests/unit/test_skeleton_buildpacks_ready.py`. The Procfile still has to reach `paruff/python-fawkes-path`.

## Versions (read 2026-12-17)

- Builder `paketobuildpacks/ubuntu-noble-builder:0.0.238` (2026-12-04), lifecycle 0.21.30, CNB user and group 1001.
  Paketo publishes a new builder most days; the newest a week old or more is used, per ADR-040's 7-day wait.
- Run image `paketobuildpacks/ubuntu-noble-run:0.0.169` (2026-12-10), pinned because the builder's default run image is
  `:latest`. Both are pinned by tag and digest.

## What breaks for existing services

- **No Dockerfile:** anything a service's Dockerfile does is ignored. The skeletons' `apt-get upgrade`, removal of pip,
  npm and corepack, non-root user, `EXPOSE` and `HEALTHCHECK` all go. Kubernetes probes already cover health.
- **Start command:** Python needs a `Procfile`; Node.js uses the `start` script; Java runs the Spring Boot jar.
- **User:** the image runs as UID 1001, and app files under `/workspace` belong to it. The skeleton Deployments set
  `runAsUser: 65534`, which may not be able to read them. Needs checking on the first live run; the likely fix is
  `runAsUser: 1001`.
- **Java tracing:** the Java Dockerfile adds the OpenTelemetry agent. The pinned builder's Java buildpack has no
  OpenTelemetry buildpack, so traces stop until it is replaced, for example by OpenTelemetry Operator injection.
- **Image base and findings:** images move from Debian slim or Alpine to Ubuntu Noble. Their Trivy findings are not
  known yet; the trivy step in the golden path still blocks on fixable high or critical findings.
- **Existing scaffolded services** keep their Dockerfiles until they adopt the new skeleton files.

## Verification Strategy

- `tests/unit/test_buildpacks_task.py` was red before the Task existed and is green now. It checks the pins, the
  non-root build after a root prepare step, no layer cache (#2951), the digest result, Argo CD sync, and that the golden
  path still uses kaniko.
- `tests/unit/test_version_pins.py` and `tests/unit/test_pipeline_build_cache.py` stay green.
- Not verified here (no cluster access): the lifecycle flags `-run-image` and `-report` under platform API 0.9, and the
  push with the mounted registry config. After merge, run one TaskRun against `paruff/python-fawkes-path` (with a
  `Procfile` on a branch), check the digest result, then scan that digest with Trivy and compare it with the current
  kaniko image before PR 2.
