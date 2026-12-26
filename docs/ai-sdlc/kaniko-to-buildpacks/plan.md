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

## Step 2: the Python golden path

A proof run on `fawkes-dev-aks` on 2026-12-17 (`buildpacks-proof-dw9zg`) built `paruff/python-fawkes-path` from a
branch with a `Procfile` and pushed it, so the Task works on the cluster.

The golden path is one Pipeline for all languages, and scan, sign and promote read the digest from
`build-and-push`. A task that reads a result of a skipped task is skipped too, so a second builder can't just be
added beside kaniko. Instead:

- `build-with-buildpacks` (Python) runs the Task and `build-with-kaniko` (Java, Node.js) runs kaniko. Each is
  guarded by `when` on the `language` parameter and waits for every gate.
- Both write the digest to `.fawkes-image-digest` in the source workspace. The Task gets an optional `digest-file`
  parameter for that.
- `build-and-push` runs after both, checks the file holds one `sha256:` digest and returns it as its `digest`
  result, so scan, sign and promote are unchanged.

The `Procfile` reaches `paruff/python-fawkes-path` in its own PR there; this change needs it on that repo's
`main` before a Python run can pass. The skeleton's own `tekton-pipeline.yaml` and `Dockerfile` move in a later PR.

## Step 3: the first Buildpacks image's scan findings

The first real run, `python-fawkes-path-7dzln` on commit `4b153b5`, built the image and then failed. Trivy found 25
fixable high findings and no critical ones, and the `scan-image` gate blocks on those:

| Where | Findings | Cause | This change |
| --- | --- | --- | --- |
| `cnb/lifecycle/launcher` | 6 | Go 1.27.4 standard library | Builder 0.0.238 to 0.0.247: lifecycle 0.21.30 to 0.21.32, whose `go.mod` is Go 1.27.5 |
| Ubuntu `login`, `passwd` | 2 | shadow-utils 4.13+dfsg1-4ubuntu3.2 | Run image 0.0.169 to 0.0.177, rebuilt daily with Ubuntu's updates |
| Python `msgpack`, `urllib3` | 4 | pip 26.2.2's own vendored copies, not app dependencies | Paketo pip 0.30.5 also offers pip 26.3.0, which vendors msgpack 1.2.4 and urllib3 2.8.0, if it picks it |
| Python `setuptools` 70.3.0 | 1 | Also vendored by pip, still 70.3.0 in pip 26.3 | None |
| `paketo-buildpacks_cpython/.../exec.d/0-env` | 6 | Go 1.27.4 | None: cpython 1.20.0's `go.mod` is still Go 1.27.4 |
| `paketo-buildpacks_ca-certificates/helper` | 6 | Go standard library | None: still ca-certificates 3.14.8 |

Paketo's Python default is 3.11, while the Dockerfile image ran 3.13. The lifecycle does not read an app's
`project.toml`, so the Task gets a `build-env` parameter. Each `NAME=value` line becomes a file in the platform's
`env` folder, which is how `pack build --env` passes settings. The golden path sets `BP_CPYTHON_VERSION=3.13.*`.

The last three rows are expected to stay after this change, so the gate will likely still fail. They need a
newer Paketo release, or a decision on accepting them for a while.

### Rescan after builder 0.0.247 (run `python-fawkes-path-vn4mf`, 2026-12-18)

The image ran Python 3.13 and pip 26.3. Ubuntu, the launcher and pip's msgpack and urllib3 came back clean, so 25 high
findings fell to 13: the cpython `exec.d` binary (6), the ca-certificates helper (6) and pip's vendored setuptools (1).

Builder 0.0.249 (released 2026-12-18) ships cpython 1.20.1, whose `go.mod` is Go 1.27.5, and pip 0.31.0 (pip 26.3.0
or 26.3.1). ca-certificates is still 3.14.8. So the next change:

| Where | Findings | Change |
| --- | --- | --- |
| `paketo-buildpacks_cpython/.../exec.d/0-env` | 6 | Builder 0.0.249: cpython 1.20.1, built on Go 1.27.5 |
| `paketo-buildpacks_ca-certificates/helper` | 6 | `BP_RUNTIME_CERT_BINDING_DISABLED=true`: the helper only loads CA certificates from runtime bindings, which no golden path mounts, so it is left out of the image |
| Python `setuptools` 70.3.0 | 1 | None: pip 26.3.1 still vendors setuptools 70.3.0 |

The last row needs the maintainer's decision: accept CVE-2025-47273 for a set time (the scan step has no exception
list today), or wait for pip to update its vendored copy.

### Rescan after #3251 (run `python-fawkes-path-bmp5s`, 2026-12-18)

13 findings fell to 1: the helper is gone and `exec.d/0-env` is clean. The one left is CVE-2025-47273 in the
setuptools 70.3.0 that pip vendors. pip ships only `pkg_resources` from it, not `package_index`, where the flaw is,
and pip's main branch still pins 70.3.0. The maintainer accepted it until 2027-03-31: `trivy-scan` now reads a
dated accepted-findings list (one PURL per entry), and the entry is recorded in `SECURITY.md`.

Python 3.14 comes later, as its own PR, once the Buildpacks image passes the scan. Changing Python in this PR as well
would make it hard to tell which change broke something. Paketo cpython 1.20.0 already lists 3.14.10 and 3.14.11.
Before that PR, check that python-fawkes-path's dependencies (FastAPI, uvicorn, gRPC, OpenTelemetry) install and pass
their tests on 3.14.

## Step 4: the Node.js golden path

Run `python-fawkes-path-l7c7j` (2026-12-18) promoted the first Buildpacks image, `4b153b5`, through
python-fawkes-path-gitops#30; staging and prod run it. Promotion first failed with a 403 until the maintainer gave
the gitops token write access to that repo.

Proof run `buildpacks-proof-nodejs-rh9b5` built nodejs-fawkes-path's main with builder 0.0.249 and
`BP_NODE_VERSION=24.*`, with no Procfile: Paketo starts the app from package.json. Its scan (fixable HIGH and
CRITICAL only) found nothing in Ubuntu and 30 HIGH:

| Where | HIGH | Fix |
|---|---|---|
| `paketo-buildpacks_ca-certificates/helper` | 6 | `BP_RUNTIME_CERT_BINDING_DISABLED=true`, already set for Python and now shared |
| npm's bundled `tar` 7.5.22, in the node-engine layer | 22 | Fixed in tar 7.5.24 and 8.0.0; needs a Node.js with a newer npm in a later builder |
| `paketo-buildpacks_npm-install/.../exec.d/0-setup-symlinks`, golang.org/x/net 0.63.0 | 2 | Fixed in 0.64.0; needs a later npm-install buildpack (0.0.249 ships 2.4.1) |

The image's start process is `sh /workspace/source/start.sh` from npm-start, built from package.json's
`node src/index.js`, so npm runs only at build time. The maintainer accepted the 24 findings until 2027-01-31
(2026-12-18): they are on `trivy-scan`'s accepted-findings list and in `SECURITY.md`, and the scan fails on them
again from that date unless a later builder has fixed them.

nodejs-fawkes-path-gitops still runs the pod as 65534; like python-fawkes-path-gitops#29, it needs user and group
1001 before the first Buildpacks image deploys.

## Step 5: the Java golden path

A proof build of java-fawkes-path's main branch (2026-12-19) built with Paketo's Maven and Spring Boot buildpacks
and Java 21. The builder's Java buildpack has no OpenTelemetry buildpack, so the Dockerfile's agent goes. The
maintainer chose to keep the same agent (2.34.0) by attaching it from the app with OpenTelemetry's runtime-attach
library (paruff/java-fawkes-path#10). That library attaches only on a JDK, so the golden path sets
`BP_JVM_TYPE=JDK`. A second proof build of that branch with the JDK came to about 338 MB compressed, against about
151 MB with the JRE, and both scans found only the two golang.org/x/net findings in jvm-vendors' helper, the same
package and version already accepted for Node.js until 2027-01-31.

This step builds Java with the Buildpacks Task and removes the golden path's kaniko task, which no language uses
any more. java-fawkes-path-gitops needs user and group 1001, the OpenTelemetry settings the Dockerfile used to set,
and room for the JVM before the first Buildpacks image deploys. The kaniko image pin, the skeletons' Dockerfiles
and kaniko steps go in the clean-up step.

## Step 6: clean-up

All three golden paths run Buildpacks images (2026-12-19): Python 4b153b5, Node.js 1c35ff6 and Java 27352d9. The
Java pod's log shows the agent attached from the app and the memory calculator's heap of about 400 MB under the
1Gi limit. This step moves the service templates to the same build: each skeleton pipeline calls the
`buildpacks-build` Task with its language's settings, the skeleton Dockerfiles go, the skeleton Deployments run as
user and group 1001, and the Java skeleton attaches the OpenTelemetry agent with runtime-attach and sets the
exporter settings its Dockerfile used to set. Kaniko leaves the version inventory. The deferred Harbor README and
the multi-provider notes still describe kaniko as history.

## Builder 0.0.252 and run image 0.0.180 (2026-12-23)

`ubuntu-noble-builder:0.0.252` (digest `sha256:4f9ca6f2...`) and `ubuntu-noble-run:0.0.180` (digest `sha256:4bc556d0...`)
replace 0.0.250 and 0.0.177. The builder has the same 153 buildpack versions as 0.0.250, so this brings newer Ubuntu
packages only. It does not fix the accepted x/net findings: npm-install 2.4.2 and jvm-vendors 1.3.1 (released 2026-12-23)
move x/net to v0.65.0, but no builder ships them yet. The buildpack task's comments no longer name the old builder, and
`test_no_kaniko_reference_left_in_tekton_or_templates` keeps `platform/apps/tekton` and `templates/` free of it (#3220
done when).

## Builder 0.0.255 and run image 0.0.182 (2026-12-26)

`ubuntu-noble-builder:0.0.255` (released 2026-12-25, digest `sha256:96c9346e...`) and `ubuntu-noble-run:0.0.182`
(digest `sha256:864eaa14...`) replace 0.0.252 and 0.0.180. The builder ships npm-install 2.4.2 and jvm-vendors 1.3.1,
whose helpers are built with golang.org/x/net v0.65.0 (read from the binaries' build info), so the CVE-2026-97044 and
CVE-2026-97047 acceptances for the Node.js and Java images are removed. It also moves nodejs to 11.2.1, java to
25.1.0, python to 2.74.0 (cpython 1.20.2, pip 0.31.1) and node-engine to 9.1.1, whose newest Node 24 is still
24.23.0, so npm's bundled tar 7.5.22 stays accepted. After merge, read `scan-image` for each golden path: a finding
that comes back fails the build, which is the intended check.

## Verification Strategy

- `tests/unit/test_buildpacks_task.py` was red before the Task existed and is green now. It checks the pins, the
  non-root build after a root prepare step, no layer cache (#2951), the digest result, Argo CD sync, and that the golden
  path still uses kaniko.
- Step 3b: `tests/unit/test_buildpacks_task.py` (builder 0.0.249) and `tests/unit/test_pipeline_python_buildpacks.py`
  (no certificate helper) were red first, then green. The next Python run's `scan-image` log is the real check.
- `tests/unit/test_version_pins.py` and `tests/unit/test_pipeline_build_cache.py` stay green.
- Step 2: `tests/unit/test_pipeline_python_buildpacks.py` checks the two builders, their `when` and gates, and the
  digest hand-off. It was red on main and is green with the change, with `test_pipeline_build_cache.py`,
  `test_pipeline_signs_and_sboms.py` and `test_buildpacks_task.py` updated to the new task names. After merge: a
  push to `python-fawkes-path` main runs green through scan and promote, and a Java or Node.js run still builds
  with kaniko. Not done yet: a Trivy scan of the Buildpacks image against the current kaniko image. The pipeline's
  `scan-image` gate fails on any fixable high or critical finding, so that scan decides whether the switch can
  merge.
- Not verified here (no cluster access): the lifecycle flags `-run-image` and `-report` under platform API 0.9, and the
  push with the mounted registry config. After merge, run one TaskRun against `paruff/python-fawkes-path` (with a
  `Procfile` on a branch), check the digest result, then scan that digest with Trivy and compare it with the current
  kaniko image before PR 2.
- Step 3: `test_buildpacks_task.py` checks the new pins and the `build-env` files, and
  `test_pipeline_python_buildpacks.py` checks that Python asks for 3.13. Both were red before the change. The
  `build-env` loop was run locally with two lines, with an empty value and with a bad line. After merge: run the proof
  run again or push to `python-fawkes-path`, check `python3.13` in the image, and scan it. Which findings remain decides
  the next step.

## Builder 0.0.250 (2026-12-19)

The owner asked for a bump to clear the accepted Node.js and Python findings. `ubuntu-noble-builder:0.0.250`
(released 2026-12-19, digest `sha256:d37e5f8a...`) replaces 0.0.249 in `buildpacks-build-task.yaml`, the two skeleton READMEs and
`tests/unit/test_buildpacks_task.py` (red against the old pin, then green). The run image stays at 0.0.177.

## Verification Strategy

Offline: the pin test and the buildpack and skeleton unit tests. Not proved by this PR: whether 0.0.250 fixes the findings accepted until
2027-01-31. After merge, run the pipeline for `nodejs-fawkes-path` and read `trivy-scan`; remove an accepted-findings entry only for a finding the
scan no longer reports, and keep the entries it still reports.
