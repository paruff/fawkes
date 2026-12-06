# Plan: Backstage BDD features become config tests and live checks

KL-19, slice for #2698. `backstage-deployment.feature` (9) and `backstage-techdocs.feature` (9) mixed claims about a
running Backstage (HTTPS ingress, SSO, 2 replicas, catalog persistence) with configuration. Several were already false.

Split by what each check needs:
- `tests/unit/test_backstage_values.py` (10 tests, 5 expected failures): chart version pinned and the Application's
  values checked against the keys chart 2.11.0 reads; image tag pinned; ingress deliberately off (#2375); metrics
  ServiceMonitor on; TechDocs builder, generator and publisher config; platform component and system carry a
  `techdocs-ref`; catalog stored in Postgres with credentials from a sealed secret and the role created by the
  shared CloudNativePG cluster.
- `tests/smoke/test_backstage.py` (8 read-only tests, 1 expected failure): Application Synced and Healthy, replicas
  ready, the liveness and readiness endpoints answering through the API-server proxy, probes aimed at endpoints
  Backstage serves, no Ingress exposes it, the database connection injected.

What the live cluster and the chart showed (issue #2726):
- Eleven values sit at the top level of the Application's Helm values, where the chart ignores them. The deployed
  Backstage has one replica (values say 2), no resource requests or limits, no securityContext and no techdocs volume.
- The probe path in the values, `/healthcheck`, is not a Backstage endpoint; the chart defaults are right and
  hide it.
- `platform/apps/backstage/values.yaml` disagrees with the Application's values.
- The old scenarios expected an HTTPS ingress; there is deliberately none.

Each is pinned by a strict `xfail` (they fail the build once the config is fixed, forcing the marker's removal).
The key-list guard is the durable part: it catches the whole class of mistake on any chart bump.

Not ported: SSO login and redirect, catalog queries, "survives a restart" (need a signed-in session or a disruptive
action; not read-only).

## Verification Strategy

- Static: 10 pass, 5 xfail. Mutating the Application and app-config (chart version, image tag latest, ingress on,
  publishDirectory) failed four; with the ignored keys moved under `backstage:` the guard fails as XPASS(strict);
  files restored.
- Live: 7 pass, 1 xfail on `fawkes-dev-aks`. Pointing the namespace at `kube-system` failed 5; restored.
- The chart key lists come from `helm show values backstage/backstage --version 2.11.0`.
