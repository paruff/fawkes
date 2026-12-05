# OC-2 — Remove retired manifests (#2312)

## Retired components (ground truth)

- **DevLake** — decommissioned 2026-09-16, `EXECUTION_QUEUE.md:10,18`; ADR-038; guarded by `tests/unit/test_devlake_removed.py`.
- **Jenkins** — replaced by Tekton, `EXECUTION_QUEUE.md:20` (DONE), ADR-036; dir removed in `54e48ebb` (#1819).

Both `platform/apps/devlake/` and `platform/apps/jenkins/` are already gone. OC-2 removes the
**orphaned YAML still referencing them**.

## In scope

Delete deployable YAML whose subject is a retired component, plus the wiring that reads it.
**Out:** live-component behaviour, docs/ADRs (historical records), dashboards (stale panels, not
re-appliable manifests).

## Steps (red → green)

1. **Delete** `externalsecret-jenkins-admin.yaml`, `backstage-jenkins-credentials-sealed.yaml`,
   `additional-scrape-configs.yaml` (its only content is the jenkins job).
   - red: `kustomize build` fails — resource listed but missing.
   - green: remove the resource lines from `external-secrets/kustomization.yaml` and
     `backstage/kustomization.yaml` → both build.
2. **Unwire Backstage** — `backstage-application.yaml`, `values.yaml`, `app-config.yaml`
   (JENKINS_* env, `/jenkins/api` proxy, `jenkins:` plugin). All refs are `optional: true`, so
   no breakage either way; removing them keeps config honest.
   - green: `grep -i jenkins platform/apps/backstage` → 0.
3. **Unwire Prometheus** — drop `jenkins-metrics` ServiceMonitor and `JenkinsServerDown` alert.
   Neither file is in a kustomization (no `prometheus/kustomization.yaml`); validate by YAML parse.
4. **Unwire cert-manager example** — drop the `jenkins-tls` section from `certificate-example.yaml`.
5. **ApplicationSet comment** — `platform/bootstrap/platform-applicationset.yaml:100` names DevLake;
   reword to point at RETIRED.md (it is a comment, not a generator path — no file is generated).
6. **Deferred hasura** — drop the `devlake` env + `devlake-db-credentials` secret ref.
7. **Create `RETIRED.md`** — what was removed, when, why, where the replacement lives.

## Acceptance

- `grep -riE 'devlake|jenkins' platform/ --include='*.yaml' --include='*.yml'` → 0
  (RETIRED.md carries the names).
- `kustomize build` clean on `platform/apps/external-secrets`, `platform/apps/backstage`;
  `make k8s-validate` passes.
- `pytest tests/unit/test_devlake_removed.py` stays green; `make lint` green.

## Deliberately NOT touched

- `docs/adr/ADR-004`, `ADR-016` — historical records, never deleted.
- `AGENTS.md` — protected, needs maintainer approval.
- READMEs / `EXECUTION_QUEUE.md` / `CHANGELOG.md` — narrative docs, not manifests.
- Grafana dashboard panels — live component views; stale panels show "No data", harmless.
