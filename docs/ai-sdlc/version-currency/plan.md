# Plan: version currency

Intent: #2366. Rule: [ADR-040](../../adr/ADR-040-version-currency.md).
Facts: [inventory](inventory.md), [automation](automation.md).

Status lives on the project board, not here.

## Order of upgrade work

1. Security advisories or retired upstream: #2371, #2372, #2373, #2374, #2375,
   #2376, #2377.
2. End-of-life, disagreeing or automation: #2378, #2379, #2380, #2381, #2382,
   #2383, #2384, #2385, #2386, #2394, #1735.
3. The rest: #2387, #2388, #2389, #2390, #2391, #2392, #2393.

Each upgrade is one component, verified on a live cluster (#2368), and removes its
guard exception and updates its inventory row.

## Verification Strategy

For the Kyverno generate rules (#2372): on a fresh install, load the four generate
policies and create a namespace; all four objects must appear.

For cert-manager (#2381): on a throwaway kind cluster at v1.31.6, install
v1.15.3 with the old Application values and create a self-signed Certificate,
then upgrade in place to v1.21.3 with the rendered values. The three controllers
are Ready at v1.21.3, the pre-upgrade Certificate stays Ready, a Certificate
created after the upgrade is Ready, the ServiceMonitor scrapes `http-metrics` on
`/metrics`, and `platform/apps/cert-manager/validate.sh` passes. The dead
`platform/networking/cert-manager/` copy is removed, so one manifest sets the
version. After merge, on AKS: controllers and CRDs report v1.21.3, the
ClusterIssuers stay Ready and a server-side dry-run Certificate is accepted.
The Application stays OutOfSync on the pre-existing AKS-injected webhook
`namespaceSelector` drift, which `ignoreDifferences` does not cover.

For removing the Azure ingress-nginx variant (#2376): nothing applied it, so there
is no cluster change; the version guard passes and no live document points at it.
For PostgreSQL 17 to 18: before merge, restore a `pg_dumpall` backup into a
throwaway CloudNativePG cluster, upgrade it in place and compare databases,
owners, extensions and test rows. After merge, take a fresh backup first and
repeat the checks on `db-shared-dev`.

Every upgrade, before merge:

- `tests/unit/test_version_pins.py` passes with the component's exception removed.
- On a live cluster: install the old version, upgrade in place to the new one, and
  check that what depends on it still works. Also check a fresh install by any
  second install path. Record in the PR what was not covered.

For Argo CD (#2371) that means: Terraform apply old then new; Applications Synced
and tracked; metrics scraped from another namespace; the ApplicationSet
`applicationsSync` override honoured; the `dev-up.sh` Argo CD block on a clean
cluster; empty and range `chart_version` rejected.

For the Grafana chart (#2382): nothing applied the removed file, so there is no
cluster change to check. Verify that the guard passes without its exception and
that the Loki data source assertions read the live Grafana configuration.

For the Grafana image (#2382), on k3s: install the old version, save a
dashboard, upgrade in place and check that the dashboard survives, that a PromQL
query works through Grafana and that the log has no plugin errors. Repeat the
checks on a fresh install.

For nginx (#2379): on kind v1.31.6, build the new image (1.30.8-alpine) and
run a pod; `nginx -v` logs show 1.30.8, workers start, and `wget 127.0.0.1:6006/`
succeeds.

For distroless Python (#2379): on kind v1.31.6, build a test image from
`gcr.io/distroless/python3-debian13:nonroot`, run a pod; log shows Python 3.13
runs and prints the expected string.

For Node.js (#2379): on kind v1.31.6, build test image from `node:24.22.3-alpine`,
run a pod; log prints `Node.js version: v24.22.3`.

For Eclipse Temurin (#2379): on kind v1.31.6, build test image from
`eclipse-temurin:21.0.13_9-jre-alpine`; log prints `Java version: 21.0.13`.

For Maven (#2379): on kind v1.31.6, `docker run maven:3.9.16-eclipse-temurin-21 mvn --version` prints `Apache Maven 3.9.16`.

For the Argo CD controller memory limit (#2371): on a cluster running the whole
platform, sync every Application and check that the controller is not restarted
and that its memory stays below the limit.

For the priority-1 upgrades (#2372 to #2376), on AKS v1.36.5:

- CloudNativePG and PostgreSQL (#2374): upgraded in place; check the operator and
  cluster are healthy and that data and managed roles survive.
- Backstage (#2375): synced in place; check the pinned image, readiness and the
  page through the ingress.
- External Secrets (#2373) and Kyverno (#2372): neither was installed, so only a
  fresh install is checked, not an upgrade. Sync a test secret; check that
  policies admit, deny and mutate.
- ingress-nginx (#2376): the running version does not change; check traffic
  through it. The Azure variant is rendered only.

For taking Backstage off the load balancer (#2375): the chart renders no Ingress;
after merge, the Ingress is gone from the cluster, the hostname no longer answers
and port-forward still reaches a ready Backstage.

For Kubernetes (#2378): the version guard reads every cluster definition;
`terraform plan` on the dev state upgrades in place with nothing added or
destroyed. On the dev AKS cluster, back up the databases, upgrade 1.36 to 1.37
(control plane, then node pools), then check that every node reports 1.37, that
the Applications are no worse than before and that `db-shared-dev` data survives.
EKS and GKE have no account, so they are checked by `terraform validate` only.

For the Terraform providers and modules (#2387): the version guard passes and
`terraform validate` passes in every directory with a lock file. Compare `plan` for
`infra/azure` and `infra/terraform/argocd` on dev AKS with `main`. For the Helm
provider 3 upgrade, apply with the old providers and then the new ones on a
throwaway cluster; the next plan must show no changes. AWS and GCP have no account.

For the OpenTelemetry Collector (#2384): `tests/unit/test_otel_collector_image.py`,
and the rendered config passes `validate` on the new image. After merge, on AKS:
agent pods run the chart's image, and metrics, logs and traces still arrive.
Full nodes left agents `Pending`: `tests/unit/test_otel_agent_priority.py`, then
on AKS the DaemonSet reaches desired = ready.

For Tempo and Loki (#2383): `tests/unit/test_tempo_loki_charts.py`; a server-side
dry run of both rendered charts over the live StatefulSets; and, on one volume,
old then new images with the rendered configs: a trace and a log line written
before the upgrade must still be readable. After merge, on AKS: both Applications
Synced and Healthy, the same PVCs bound, and data from before the sync readable.

For kube-prometheus-stack (#1735): on k3s, with Argo CD, sync the old version,
save a dashboard and a silence, then apply the new Application. The CRDs move to
the new operator version, the PVCs stay bound, the dashboard, silence and old
samples survive, and the same targets are up with no unhealthy rule. Also check a
fresh install and the `scripts/dev-up.sh` block over the old chart. After merge,
on AKS: repeat the target, rule, PVC and CRD checks.

For the node-exporter priority class (#1735): a full node left its pod `Pending`
and stalled the rollout. `tests/unit/test_node_exporter_priority.py`, the
rendered DaemonSet passes a server-side dry run, then after merge on AKS: all
node-exporter pods Ready on the new image, `prometheus-stack` Healthy, and any
evicted pod running again.

For Tekton (#2389): `tests/unit/test_tekton_app_syncs.py`. On a throwaway
cluster, install the old releases and upgrade in place: before and after, a signed
push to the EventListener starts one run and a badly signed one none, and the
clone, lint, test and build steps pass. After merge, on AKS: the `tekton`
Application is Synced and Healthy and one golden path run completes, which also
covers `set-security-context` on Azure disks.

For SonarQube (#2390): `tests/unit/test_sonarqube_app.py`. It is not installed on
AKS, so install it fresh with Argo CD on a throwaway k3s cluster with PostgreSQL
18: status is `UP`, health `GREEN`, the extra plugins load and one scan returns a
quality gate result. Upgrading an existing 10.7 database is not covered.

For external-dns (#2391): upgrade chart from 1.15.0 to 1.24.0. On a throwaway
cluster, install the old Application, sync, then upgrade in place: verify the
Application is Synced and Healthy, the Deployment rolls to the v0.24.0 image,
TXT records are created for test Ingresses, and the ServiceMonitor (if enabled)
scrapes metrics. On AKS: repeat the sync check; verify the external-dns pod
runs v0.24.0 and DNS records for fawkes.idp resolve. DevLake removal is
validated by `tests/unit/test_devlake_removed.py` (no DevLake files remain,
Alertmanager has no DevLake receiver).

## Progress

- #2385 (2026-12-23): the Node.js template's Tekton steps run `node:24.22.3-slim`,
  the DAST task ZAP 2.17.0 and the `reconcile-bootstrap` CronJob the digest-pinned
  `alpine/k8s` 1.37.4; `tests/unit/test_image_pins_2385.py`. Left for a follow-up:
  the Makefile's golangci-lint image, devfile images, redis, kustomize, shfmt, Go
  and the unpinned CI installs.
- #2385 (2026-12-23): the Node.js template moves from `-slim` to `node:24.22.3-alpine`, the golden path's variant,
  because it has the fewest critical and high findings (Trivy 0.77.0: 0 critical and 13 high OS findings, against 1
  critical and 29 high on `-slim`). The rest of the follow-up is #3601; the Makefile image is #3600.
- #3601 (2026-12-23): Redis moves from `redis:7-alpine` to `redis:8.12.2-alpine` in the image smoke test, the
  smart-alerting compose file and the deferred Hasura app: the fewest high findings of the candidates (Trivy 0.77.0:
  9, against 13 for `7-alpine` and 52 for Debian `8.12.2`), no critical (`tests/unit/test_image_pins_3601.py`).
- #3601 (2026-12-23): the deferred apps' busybox init containers (focalboard, plausible, unleash) move from 1.36 to
  1.38.0, the latest release (`tests/unit/test_deferred_busybox.py`).
- #3601 (2026-12-23): the registry plane's default test image moves from `busybox:1.36` to `busybox:1.38.0`, the
  latest release; Trivy reads no OS packages in the static image, so there's no CVE count to compare
  (`tests/unit/test_registry_plane_test_image.py`).
- #3601 (2026-12-23): the AI golden-path devfile moves from TensorFlow 2.15.0 to `2.22.1-gpu-jupyter`, the newest
  tag on Docker Hub (`tests/unit/test_devfile_images.py`). Not scanned: the GPU image is several GB. The Python
  devfile's `universal-developer-image:ubi8-latest` stays until quay.io can be read to pick a fixed tag.
