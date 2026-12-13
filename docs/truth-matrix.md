# Truth matrix

Every claim in this repository has one source of truth. When a document
disagrees with that source, correct the document — not the source. This table
records the claims that have drifted, the file or issue that settles each one,
and where else the claim is stated.

Verified 2026-12-05 against `main`.

| Claim | Source of truth | Also stated in |
| --- | --- | --- |
| Release status: Alpha shipped 2026-12-08; Beta and Production are not built | [Issue #1808](https://github.com/paruff/fawkes/issues/1808) (closed 2026-12-08) and [golden-path-verification run 48161210740](https://github.com/paruff/fawkes/actions/runs/48161210740) | `README.md` status line; `docs/BACKLOG.md` Current State; `docs/prd/active.md` Current phase |
| DORA has native PromQL rules for five keys; Alpha verifies deployment frequency and lead time | `platform/apps/prometheus/rules/dora.yml` and `VISION.md` | `README.md` DORA section and feature list |
| The platform runs 17 services; two monoliths are scaffolded; no service has been migrated | The `services/` tree, `docs/KNOWN_LIMITATIONS.md` KL-17, [issue #2116](https://github.com/paruff/fawkes/issues/2116) | `docs/ARCHITECTURE.md` Platform Services; `docs/DEPLOYMENT_STRATEGY.md` |
| OpenBao holds the platform's secrets; HashiCorp Vault was never deployed | [ADR-037](adr/ADR-037%20openbao-secrets-management.md), `platform/apps/openbao/`, `platform/apps/openbao-secrets/`, and the OpenBao row in [`docs/ai-sdlc/version-currency/inventory.md`](ai-sdlc/version-currency/inventory.md) | `AGENTS.md` §5; `README.md`; `docs/KNOWN_LIMITATIONS.md` KL-18; `docs/ARCHITECTURE.md`; `docs/DEPLOYMENT_STRATEGY.md` |
| OpenBao is deployed by Argo CD and synced by the External Secrets Operator; no Terraform module or provider deploys it | ADR-037's status section and `platform/apps/openbao/openbao-application.yaml` | `docs/KNOWN_LIMITATIONS.md` KL-18; `docs/ARCHITECTURE.md` §6; `docs/DEPLOYMENT_STRATEGY.md` |

## README components

Every component named in the README links to the file that defines it (or to
the repository that owns it).

| Component | Defining file |
| --- | --- |
| Backstage | [`platform/apps/backstage/README.md`](../platform/apps/backstage/README.md) |
| Mattermost | [`platform/apps/mattermost/README.md`](../platform/apps/mattermost/README.md) |
| Tekton | [`platform/apps/tekton/README.md`](../platform/apps/tekton/README.md) |
| ArgoCD | [`platform/apps/argocd/README.md`](../platform/apps/argocd/README.md) |
| Prometheus & Grafana | [`platform/apps/prometheus/README.md`](../platform/apps/prometheus/README.md) |
| Loki | [`docs/observability/index.md`](observability/index.md) |
| SonarQube & Trivy | [`docs/security.md`](security.md) |
| Dojo Environment | [uFawkesDojo](https://github.com/paruff/uFawkesDojo) |
| OpenBao | [`platform/apps/openbao/openbao-application.yaml`](../platform/apps/openbao/openbao-application.yaml) |
| CI direction (Tekton + uFawkesPipe) | [`docs/DEPLOYMENT_STRATEGY.md`](DEPLOYMENT_STRATEGY.md) |
| Observability stack | [`docs/observability/index.md`](observability/index.md) |
