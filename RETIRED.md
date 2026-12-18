# Retired components

Components listed here are **gone from this repository**. Nothing under `platform/`
may name them again — `tests/unit/test_retired_manifests.py` enforces it. Their names
live in this file instead of in deployable manifests, so the record survives without
the risk of a dead manifest being re-applied.

| Component | Retired | Replaced by | Decision |
| --- | --- | --- | --- |
| DevLake | 2026-09-16 | native PromQL recording rules (`platform/apps/prometheus/rules/dora.yml`) plus the `dora-metrics` service | ADR-038 |
| Jenkins | 2026-09-16 | Tekton (`platform/apps/tekton/`) | ADR-036 |

Background: `EXECUTION_QUEUE.md` records both retirements as done; `docs/adr/ADR-004`
and `docs/adr/ADR-016` are superseded by ADR-036/038 respectively.

## Removed by OC-2 (#2312)

Manifests deleted outright:

- `platform/apps/external-secrets/externalsecret-jenkins-admin.yaml` — an
  `ExternalSecret` that created `jenkins-admin` in the `jenkins` namespace from the
  `jenkins/admin/password` store key. Dropped from that app's `kustomization.yaml`.
- `platform/apps/backstage/secrets/backstage-jenkins-credentials-sealed.yaml` — sealed
  `backstage-jenkins-credentials` Secret. Dropped from that app's `kustomization.yaml`.
- `platform/apps/prometheus/additional-scrape-configs.yaml` — the entire file was one
  scrape job pointing at the retired CI server.

References removed from live manifests:

- `platform/apps/backstage/` — `JENKINS_USERNAME`/`JENKINS_API_KEY` env entries
  (`backstage-application.yaml`, `values.yaml`), the `/jenkins/api` proxy route and the
  `jenkins` plugin block (`app-config.yaml`).
- `platform/apps/prometheus/servicemonitors.yaml` — the `jenkins-metrics` ServiceMonitor (file removed 2026-12-18; Argo CD monitors live in `prometheus-application.yaml`).
- `platform/apps/prometheus/slo-alerting-rules.yaml` — the `JenkinsServerDown` alert.
- `platform/apps/cert-manager/certificate-example.yaml` — the `jenkins-tls` example
  `Certificate`, its SAN in `wildcard-tls`, and the example Ingress snippet.
- `platform/apps-deferred/hasura/values.yaml` — the `devlake` database entry and its
  `devlake-db-credentials` secret reference.

## References swept in this change

Not deployable manifests, but they still named a retired component:

- `platform/apps/prometheus/platform-components-health-dashboard.yaml` and its JSON
  source `platform/apps/grafana/dashboards/platform-components-health-dashboard.json` —
  five panels, the dashboard description, and the job-name filter in the latency
  histogram. The two files are kept in step so regenerating the ConfigMap cannot
  reintroduce the panels.
- `platform/apps/prometheus/rules/dora.yml` — two comments, one a historical incident
  note, one describing what `dora-metrics` replaced.
- `platform/apps/tekton/golden-path-pipeline.yaml` — the promotion-marker comments.
- `platform/bootstrap/platform-applicationset.yaml` — the generator scope comment.
- Three DORA dashboard descriptions.

## Enforced by

`tests/unit/test_retired_manifests.py` fails if any manifest under `platform/` names a
retired component again.

## Deliberately not touched

- **ADRs** — `docs/adr/ADR-004 jenkins 4 ci.md` and `docs/adr/ADR-016 devlake-dora-strategy.md`
  are superseded, not deleted. ADRs are a permanent decision log; ADR-036/038 record the
  retirement itself.
- **Narrative docs** — `AGENTS.md`, `README.md`, `docs/**`, `CHANGELOG.md`,
  `EXECUTION_QUEUE.md`, and the runbooks describe history and current state, including
  the fact that these components are gone. They are not manifests.
- **`tests/unit/test_devlake_removed.py`** — keeps guarding the DevLake removal; its
  name contains a retired component on purpose.
