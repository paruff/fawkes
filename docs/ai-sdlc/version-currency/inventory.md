# Version inventory (#2366)

Read on 2026-11-27 from `main` at `febe2c7b`. Nothing was upgraded then;
rows that say "verified on AKS" were updated by later upgrade PRs.
The rule is [ADR-040](../../adr/ADR-040-version-currency.md).

Sources: each chart repository's `index.yaml` (highest non-prerelease), GitHub
releases, the Terraform registry, python.org, and endoflife.date for support
status. Dates are publication dates. "n/r" means not read. State is **current**,
**behind** (with its issue) or **exception** (with its reason).

## Helm charts

| Component | Set in | Pinned (date) | Latest stable (date) | Support / EOL | State |
|---|---|---|---|---|---|
| Argo CD chart | `scripts/dev-up.sh`; `infra/terraform/argocd/{variables.tf,README.md}`; `modules/argocd-helm/{variables.tf,README.md,terraform.tfvars.example}`; `platform/apps/README.md` | 10.20.9 (2026-12-10), app v3.6.6 | 10.20.12 (2026-12-14), app v3.6.6 | n/r | current (#3054): 10.20.9 is the first chart with v3.6.6, 5 days old, so inside the 7-day wait (ADR-040) on the owner's approval of 2026-12-15; v3.6.3 had 24 high or critical findings, v3.6.6 has 9. Was #2371, verified on k3s v1.35.0 2026-11-28 |
| Argo Rollouts | `platform/apps/argo-rollouts/` | 2.44.0 (2026-12-12), app v1.11.0 | 2.44.1 (2026-12-14) | n/r | current (#3054): 3 days old, inside the 7-day wait (ADR-040) on the owner's approval of 2026-12-15; v1.10.0 had 16 high or critical findings, v1.11.0 has 1 |
| Backstage | `platform/apps/backstage/`; `scripts/dev-up.sh` | 2.11.0 (2026-11-17); image 1.55.2 | 2.11.0 (2026-11-17) | n/r | current (#2375, verified on AKS v1.36.5 2026-11-28). Image: 1.55.2 is the newest release tag on ghcr; upstream v1.57.4 publishes no image tag there. Most chart values in the manifest are still ignored (wrong nesting). Exception: image advisories (22 by version range, 7 high) accepted while Backstage has no public ingress; re-check when a newer image tag is published |
| cert-manager | `platform/apps/cert-manager/` | v1.21.3 (2026-10-23) | v1.21.3 (2026-10-23) | 1.21 supported | current (#2381). One version: the dead `platform/networking/cert-manager/` Application was removed. v1.21.3's values schema rejects the old `servicemonitor.path`/`targetPort`; the chart now uses its own `http-metrics`/`/metrics` defaults, and the label is set with `prometheusInstance: kube-prometheus`. Upgrade verified live on kind v1.31.6: v1.15.3 → v1.21.3 in place, 3/3 controllers Ready at v1.21.3, Certificates created before and after the upgrade Ready, ServiceMonitor scrapes, `validate.sh` passes. Also verified on AKS v1.37.1 (2026-12-03): Argo CD synced #2608 in place, 3/3 controllers and the six CRDs report v1.21.3, the three ClusterIssuers are Ready, the ServiceMonitor scrapes, and a server-side dry-run Certificate is accepted. The Application remains OutOfSync only on a pre-existing AKS-injected webhook `namespaceSelector` that the chart does not render |
| Chaos Mesh | `platform/apps/chaos-mesh/` | 2.8.10 (#3054) | 2.8.10 | n/r | current (#3054); images kept on ghcr.io (chart default is now cr.chaos-mesh.dev); add-on, not in the default install (#3117) |
| CloudNativePG | `platform/apps/postgresql/` | 0.29.2 (2026-11-17); PostgreSQL 18.7 | 0.29.2 (2026-11-17); PostgreSQL 19.0 | 17 supported | current (#2374, verified on AKS v1.36.5 2026-11-28, upgraded in place). PostgreSQL: see its row |
| external-dns | `platform/networking/external-dns/` | 1.24.0 (2026-11-19) | 1.24.0 (2026-11-19) | n/r | current (#2391) |
| External Secrets | `platform/apps/external-secrets/` | 2.15.0 (2026-11-10) | 2.15.0 (2026-11-10) | n/r | current (#2373, verified on AKS v1.36.5 2026-11-28, fresh install; no upgrade from 0.9 tested) |
| Grafana chart | none: Grafana comes from `kube-prometheus-stack` | removed (#2382): unapplied `helm-release.yml` with `latest` | n/a | n/a | current |
| ingress-nginx | `platform/apps/ingress-nginx/`; `platform/networking/ingress-controller/` | 4.15.1 (2026-03-19) | 4.15.1 (2026-03-19) | **upstream archived** | exception: one version, 4.15.1 (running on AKS 2026-11-28), until a replacement is chosen (#2376). Azure variant removed |
| kube-prometheus-stack | `platform/apps/prometheus/`; `scripts/dev-up.sh` | 93.11.1 (2026-11-26) | 94.2.2 (2026-11-29) | n/r | exception (#1735): 94.x is a new major still inside the 30-day wait (ADR-040), and 93.11.1 ships the same operator, v0.95.2. 93.0.0 (2026-11-07) was itself inside that wait, and 93.11.1 inside the 7-day wait; taken on maintainer instruction. Upgraded in place from 89.2.2 with Argo CD and from 67.9.0 with the `dev-up.sh` block, and installed fresh, on k3s v1.37.2 (2026-11-30). Verified on AKS v1.37.1 (2026-11-30): Synced but Progressing, not Healthy; CRDs at 0.95.2, same PVCs, no unhealthy rules; `backstage` and `dora-metrics` targets down, as before; BDD 17 passed, 5 failed (66.3.1 recorded 12 passed, 9 failed on kind). The node-exporter rollout stalled on a full node; its `fawkes-node-agent` priority class is not yet verified there |
| Kyverno | `platform/apps/kyverno/` | 3.9.2 (v1.19.2) | 3.10.0 (2026-11-11) | n/r | exception: not 3.10.0, which stops running the `kyverno.io` policies in `platform/policies`. Fresh install verified on AKS 2026-11-28: admit, deny and mutate work; generate rules fixed and verified the same day (#2372) |
| Loki | `platform/apps/loki/` | community 21.6.4 (2026-11-28), app 3.7.11 | community 21.6.4 (2026-11-28) | n/r | current (#2383): security fix, so no wait (ADR-040): 3.7.11 updates containerd to v2.2.10, labelled HIGH (grafana/loki#26620), and only chart 21.6.4 ships it. Chart major 21 is under 30 days old; its one break (rollout-operator) is not enabled here. Live check pending |
| OpenTelemetry Collector | `platform/apps/opentelemetry/` | 0.182.0 (2026-11-22), image 0.165.0 from the chart | 0.183.2 (2026-11-24), inside the 7-day wait | n/r | current under ADR-040 (#2384); live check pending |
| sealed-secrets | `platform/apps/sealed-secrets/` | chart 2.19.3 (date n/r), image v0.28.0 (2025-01-16) | image v0.41.2 (2026-10-26); chart n/r (OCI) | n/r | behind #2388 |
| SonarQube | `platform/apps/sonarqube-application.yaml` | 2026.5.1007 (2026-11-20); Community Build 26.9.0.129388 from the chart | 2026.5.1008 (2026-11-25), inside the 7-day wait; same Community image | n/r | current under ADR-040 (#2390). Installed fresh with Argo CD on k3s v1.35.0 with PostgreSQL 18.7 (2026-11-30): status UP, health GREEN, plugins loaded, one scan passed its quality gate; Argo CD Healthy once the Ingress had an address (set by hand: that cluster had no ingress controller). Exception: Community Build 26.11.0 (2026-11-20) is newer, but the chart's own image is used. Not tested: AKS (no free CPU for it; SonarQube is not installed there), upgrading an existing 10.7 database (automated sync would do it unsupported; none found on AKS, nuc or mmm4, 2026-11-30) |
| Tempo | `platform/apps/tempo/` | community 3.2.1 (2026-10-21), app 3.1.1 | community 3.2.1 (2026-10-21) | n/r | current (#2383); live check pending |
| OpenBao (replaces Vault) | `platform/apps/openbao/` | 0.30.8 (2026-11-19), app 2.7.3 | 0.30.8 (2026-11-19) | n/r | current (#2380). Vault and its CSI driver were never deployed and are deleted (ADR-037). Verified on AKS v1.37.1 2026-12-01: static seal, self-init, reader and writer roles; 15 generated Secrets moved under External Secrets with every value unchanged; a cosign key put with `put-secret.sh` synced; the store refuses other namespaces |
| podinfo (sample) | `scripts/dev-up.sh` | 6.7.0 (2024-06-23) | 6.17.0 (2026-10-26) | n/r | exception: throwaway demo app for the local cluster |
| Weaviate | `extensions/ai/` | 17.9.0 (2026-11-23), server image 1.41.0 | 17.9.0 (2026-11-23) | n/r | current (#2392). Read from `extensions/ai/weaviate-application.yaml`: chart `targetRevision: "17.9.0"`, `image.tag: 1.41.0`. Synced and Healthy on AKS (checked 2026-12-11, per #2392) |
| DataHub | `platform/apps-deferred/datahub/` | 1.1.13, images v1.9.0 | 1.1.13 | n/r | exception: deferred, not installed (#2643); read from `platform/apps-deferred/datahub/datahub-application.yaml` |

## Vendored manifests and components with no pin

| Component | Set in | Pinned (date) | Latest stable (date) | Support / EOL | State |
|---|---|---|---|---|---|
| Tekton Pipelines | `platform/apps/tekton/upstream/` | v1.18.0 (2026-10-29) | v1.19.0 (2026-11-30), inside the 7-day wait | n/r | current under ADR-040 (#2389). Upgraded in place from v1.15.1 on k3s v1.37.2 (2026-11-30, `kubectl apply --server-side`, not Argo CD; sonar, image scan, signing, promotion and the preview and DAST tasks not tested). `set-security-context` is now `true` (upstream default since v1.16). Not yet verified on AKS |
| Tekton Triggers | `platform/apps/tekton/upstream/` | v0.38.0 (2026-11-09) | v0.38.0 (2026-11-09) | n/r | current (#2389). Upgraded in place from v0.37.0 on k3s v1.37.2 (2026-11-30): a signed push started the pipeline, a bad signature did not. Not yet verified on AKS |
| PostgreSQL | `platform/apps/postgresql/db-shared-dev-cluster.yaml`; Terraform examples | 18.7 (2026-11-09); examples 15 | 17.12 (2026-11-09); 19.0 newest GA | n/r | 18.7: in-place upgrade from 17.12 verified on a restored copy on AKS 2026-11-28 (#2374). Exception: not 19 yet (30-day wait for majors); Terraform examples stay 15 (never applied) |
| Kubernetes, AKS | `infra/azure/{variables.tf,terraform.tfvars.example}` (AKS via the Azure Verified Module) | 1.37.1, control plane and node pools | 1.37.1 offered in westeurope (2026-11-28) | 1.37 ends 2027-10-31 | pinned (#2378); not yet verified on a cluster |
| Kubernetes, EKS | `infra/aws/{variables.tf,terraform.tfvars.example}`; `modules/aws/eks` | 1.37 (minor only) | 1.37 (2026-10-01) | 1.37 ends 2027-12-01 | pinned (#2378); never applied or verified (no AWS account) |
| Kubernetes, local | `scripts/dev-up.sh` (k3s image) | v1.37.2-k3s1 | k3s v1.37.2 (2026-11-03) | n/r | pinned (#2378); not yet verified. CI's kind cluster still takes the kind-action default |
| Kubernetes, GKE | `infra/terraform/modules/gcp/` | 1.37 (minor only) | 1.37.3 (2026-11-25) | n/r | pinned (#2378); never applied or verified (no GCP project) |
| Database engines in Terraform | modules and examples | PostgreSQL 15 / 15.4, MySQL 8.0.21 | PostgreSQL 19.0, MySQL 9.7 LTS | **MySQL 8.0 EOL 2026-04-30** | behind #2374 |

## Container images

| Component | Set in | Pinned (date) | Latest stable (date) | Support / EOL | State |
|---|---|---|---|---|---|
| Python | Dockerfiles, Tekton tasks, data-quality extension | 3.13.14 (2026-06-10), 3.13.15 (2026-08-05), 3.13.18 (2026-10-25), 3.11 | 3.13.18; 3.15.2 newest GA (2026-10-25) | 3.13 EOL 2029-10-31 | behind #2379; 3.13 line held (no wheels, see `dependabot.yml`) |
| Node.js | Dockerfiles, templates, CI; Tekton | 24.22.3 (2026-11-11) | 24.22.3 (2026-11-11); 26 newest | 24 EOL 2028-04-30 | current (#2379). Verified live on kind v1.31.6: image builds, pod runs, logs `Node.js version: v24.22.3`. The Node.js template's Tekton lint and test steps moved from 22.14.0 to `24.22.3-slim` (#2385) |
| Eclipse Temurin | Java Dockerfiles | 21.0.13 (2026-11-18) | 21.0.13 (2026-11-18); 25 LTS newer | 21 EOL 2029-12-31 | current (#2379). Verified live on kind v1.31.6: image builds, pod runs, logs `Java version: 21.0.13` |
| Maven | Dockerfiles; Tekton template | 3.9.16 (2026-09-26) | 3.9.16 (2026-09-26) | n/r | current (#2379). Verified: `mvn --version` prints `Apache Maven 3.9.16` on kind v1.31.6 |
| nginx | `design-system/` | 1.30.8 (2026-11-23) | 1.30.8 (2026-11-23) | 1.28 EOL 2026-04-14 | current (#2379). Verified live on kind v1.31.6: image builds, pod starts, nginx/1.30.8 worker processes serve on port 6006, `wget 127.0.0.1:6006/` returns `remote file exists` |
| distroless Python | `.security-plane/templates/` | debian13 | debian13 base | debian13 LTS 2028-06-30 | current (#2379). Verified live on kind v1.31.6: image pulls, `python3` runs, pod log `distroless python3-debian13 works` |
| Kaniko | none | removed (#3220): the golden paths and service templates build with Cloud Native Buildpacks | n/a | **repo archived** | current |
| Trivy | Tekton pipelines; `security-and-terraform.yml` | 0.77.0 (#3054) | 0.77.0 | n/r | current (#3054): one version everywhere; the 0.74.0 image had 47 high or critical findings, 0.77.0 has 2 |
| alpine/git, sonar-scanner-cli, busybox | Tekton and service templates; busybox only in the undeployed `platform/apps-deferred/` and as `scripts/validate-plane-registry.sh`'s test image | v2.56.1 (2026-12-20), 12.5 (2026-11-23), 1.36 | v2.56.1 (2026-12-20), 12.5 (2026-11-23), busybox 1.38.0 (2026-12-15) | n/r | current (#2385) for alpine/git and sonar-scanner-cli; busybox not upgraded (not deployed). `bitnami/kubectl` 1.31.2 is gone: Bitnami's versioned tags left Docker Hub, and the PR preview Task (2026-12-20) and the `reconcile-bootstrap` CronJob (#2385) now use `alpine/k8s` 1.37.4 |
| alpine/k8s | Tekton sync check (#3223), prune and PR preview; `platform/bootstrap/reconcile-bootstrap-job.yaml` (#2385); by digest | 1.37.4 (2026-12-13) | 1.37.4 | n/r (kubectl follows Kubernetes 1.37) | current |
| ZAP | Tekton DAST task | 2.17.0 (2025-12-15) | v2.17.0 (2025-12-15) | n/r | current (#2385) |
| Fluent Bit | none | removed (#2377): the unused `platform/observability/civo/` configs (2.2.0) were deleted | n/a | n/a | current |
| OTel contrib, ADOT, X-Ray daemon | none: in-cluster OTel is the OpenTelemetry Collector row | removed (#2377): the unused `platform/observability/{gcp,aws}/` configs (0.92.0, v0.40.0, 3.3.10) were deleted | n/a | n/a | current |
| echo-server | ingress test manifest | 0.9.2 (2024-02-03) | 0.9.2 | n/r | current |
| Devfile images (universal developer, TensorFlow), redis | `platform/devfiles/`; `services/smart-alerting/docker-compose.yaml` | `ubi8-latest`, 2.15.0, `7-alpine` | redis 8.12.0 (2026-11-22) | n/r | behind #2385 |
| Devcontainer image | `.devcontainer/devcontainer.json` | 2.2.0 by digest | n/r | n/r | exception: Fawkes' sibling image, released by us |
| Grafana image | `platform/apps/prometheus/` | 13.4.0 (#3054) | 13.4.0 | n/r | current (#3054: 25 high or critical findings in 13.3.2, 9 in 13.4.0; was #2382): security fixes (CVE-2026-107561, CVE-2026-88960 in the 13.3.2 release notes), so no wait (ADR-040); set when the chart default was 13.2.1; chart 93.11.1 defaults to 13.3.2-distroless, and the override stays to keep the non-distroless image, which is the one verified. `dev-up.sh` clusters get the distroless default. Upgraded in place from 11.5.2 and installed fresh on k3s v1.37.2 (2026-11-30, `helm`, not Argo CD; Loki and Tempo queries not tested). Exception: Grafana still downloads its preinstalled drill-down apps at their newest version on start: they are not in the image, and turning preinstall off would remove those views |
| kube-state-metrics image | `platform/apps/prometheus/` | v2.21.0 (2026-12-09) (#3120) | v2.21.0 (2026-12-09) | n/r | current (#3120): clears the critical CVE-2026-37236 in v2.20.0, the default of chart 93.11.1. Drop the override when the chart defaults to v2.21.0 or later. `dev-up.sh` clusters keep the chart default |
| Weaviate server, transformers-inference | `extensions/ai/` | 1.41.0 (2026-11-23); model tag `sentence-transformers-all-MiniLM-L6-v2-1.13.3` | v1.41.0 (2026-11-23); n/r | n/r | current (#2392); same verification as the Weaviate chart row |
| DataHub images | `platform/apps-deferred/datahub/` | v1.9.0 | v1.9.1 (2026-11-19) | n/r | exception: deferred, not installed (#2643); the appVersion default is not used, all three `tag:` overrides read v1.9.0 |
| SonarQube plugins | `platform/apps/sonarqube-application.yaml` | sonar-findbugs 4.7.0 (2026-07-24), checkstyle 14.3.0 (2026-10-09), sonar-yaml 1.9.1 (2023-12-10) | the same | n/r | current (#2390). Git and JaCoCo are built in |

## Terraform, CI and CLI tools

| Component | Set in | Pinned (date) | Latest stable (date) | Support / EOL | State |
|---|---|---|---|---|---|
| Terraform CLI | workflows | 1.17.3 (2026-12-02) | 1.17.3 (2026-12-02) | n/r | current (#2385) |
| aws provider | `required_providers` and lock files | 6.73.0 (2026-11-11) | 6.74.0 (2026-11-23) | n/r | current (#2387; 6.74.0 inside the 7-day wait). Never applied (no AWS account) |
| azurerm provider | `required_providers` and lock files | 5.14.0 (2026-11-13) | 5.15.0 (2026-11-24) | n/r | current (#2387; 5.15.0 inside the 7-day wait) |
| google, google-beta providers | `required_providers` and lock files | 8.12.0 (2026-11-17) | 8.12.0 | n/r | current (#2387); `validate` only, never applied (no GCP project) |
| helm, kubernetes providers | `required_providers` and lock files | helm 3.3.0 (2026-09-02), kubernetes 3.5.0 (2026-11-05) | 3.3.0, 3.6.0 (2026-11-27) | n/r | current (#2387; 3.6.0 inside the 7-day wait) |
| http, local, random, time, tls providers | `required_providers` and lock files | http 3.6.3, local 2.9.1, random 3.9.1, time 0.14.2, tls 4.4.2 | same | n/r | current (#2387) |
| cloudinit, null providers | `infra/aws` lock file (module dependencies) | cloudinit 2.4.1, null 3.3.2 (2026-09-10) | same | n/r | current (#2387) |
| EKS and VPC modules | `infra/aws/main.tf` | 21.30.2 (2026-11-17), 6.8.0 (2026-11-17) | 21.30.2, 6.9.0 (2026-11-25) | n/r | current (#2387; 6.9.0 inside the 7-day wait) |
| TFLint | workflows | v0.66.0 | v0.66.0 (2026-11-08) | n/r | current (#2385, 2026-12-21) |
| tfsec | none | removed (#3389) | n/a | superseded by Trivy | removed (#2385, 2026-12-21): Trivy misconfig scan in `security-and-terraform.yml` |
| golangci-lint | pre-commit; `code-quality.yml` | v2.16.0 | v2.16.0 | n/r | current (#2385, 2026-12-21) |
| conftest, yq, Helm CLI | workflows | 0.71.1, v4.55.1, v4.3.3 | v0.71.1, v4.55.1, v4.3.3 (2026-12-06) | n/r | current (#2385, 2026-12-21); Helm 3 security fixes end 2027-02-10 |
| Argo CD CLI | `pre-commit.yml`; `infra/terraform/argocd/README.md` | v3.6.3 (2026-11-24) | v3.6.3 (2026-11-24) | n/r | current (#2371) |
| Prometheus Operator CRDs | `idp-e2e-tests.yml` | v0.95.2 (2026-11-12) | v0.95.2 (2026-11-12) | n/r | current (#1735) |
| uFawkesPipe (reusable workflows, hooks) | `.github/workflows/`, `.pre-commit-config.yaml`; `AGENTS.md` | v1.16.0-beta.1 pre-release; `AGENTS.md` says v1.2.0 | v2.0.1 (2026-11-20) | n/r | behind #2397 |
| gitleaks | pre-commit, workflows, `.gitops-templates/` | v8.30.1 | v8.30.1 (2026-03-21) | n/r | current (#2385, 2026-12-20) |
| kubeconform | pre-commit workflow | v0.8.0 (2026-06-04) | v0.8.0 | n/r | current |
| kustomize, shfmt | workflows | v5.8.1 (2026-02-09), v3.8.0 (2024-02-11) | v5.8.3 (2026-10-08), v3.14.1 (2026-09-06) | n/r | behind #2385 |
| ruff, pre-commit (CI installs) | workflows | unpinned `pip install` | n/r | n/r | behind #2385 |
| Go toolchain | `go.mod`, workflows | 1.26 | 1.27.4 (2026-11-10) | 1.26 supported | behind #2385 |
| Pre-commit hooks | `.pre-commit-config.yaml` | per hook | n/r | n/r | exception: Dependabot `pre-commit` updates them monthly |
| GitHub Actions | `.github/` | by SHA | n/r | n/r | exception: Dependabot updates them weekly |

## Libraries and parts outside the stack

| Component | Set in | State |
|---|---|---|
| Python libraries | 51 `requirements*.txt` | exception: ADR-034 pins them; versions differ per service until #2299/#2300 merge the services |
| npm libraries (incl. design-system) | `package.json` files | exception: tracked in #1715; no automation, see #2386 |
| Go libraries | `go.mod`, `tests/terratest/go.mod` | exception: pinned by `go.sum`; no automation, see #2386 |
| Backstage plugins | `platform/apps/backstage/plugins` | behind #3463: plugins and the advisories on image 1.55.2 move to the image we build (versions n/r) |
| OpenSearch, OpenSearch Dashboards | `platform/apps-deferred/` | exception: deferred, not installed; #1737 |
| Harbor 1.15.2 (latest 1.19.4), Eclipse Che 7.89.0, OpenReplay 1.14.0, other `apps-deferred` | `platform/apps-deferred/` | exception: deferred, not installed |

## Not verified

- "n/r" cells are real gaps: several support statuses and some dates and
  application versions were not read. The upgrade issue should fill them.

- Security advisories were counted by publication date, not checked against
  affected version ranges. Grafana and HashiCorp do not publish GitHub advisories.
- Unless a row says so, nothing here was checked against a running cluster. A pinned value is what Git
  says, not what is installed.
- Whether a manifest is applied by a bootstrap was checked only where noted.
