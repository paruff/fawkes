# Plan: sample-apps and datahub BDD features become manifest checks

KL-19, paruff/fawkes#2704. `sample-apps-deployment.feature` (9 scenarios) had no step definitions, so it never ran.
`datahub-deployment.feature` (18 scenarios) described a running DataHub; DataHub is parked (#2643). Both apps are in
`platform/apps-deferred`.

- `tests/unit/test_sample_apps_manifests.py`: for each sample app, the Argo CD Application syncs its `k8s/` dir into
  `fawkes-samples` automatically, DORA annotations, 2 replicas behind a Service and a TLS Ingress on `<app>.fawkes.idp`,
  hardening with requests and limits, probe and metrics paths that the app's own code serves, and a Backstage component
  tagged with its language.
- `tests/unit/test_datahub_manifests.py`: pinned chart and images, requests and limits, and the DB login is the stored
  `datahub_user` login.

Found, not fixed (strict `xfail`s, paruff/fawkes#2837): sample images are `harbor.fawkes.local/...:latest`; DataHub's
DB host names a cluster that no longer exists, its search backend is the deferred OpenSearch, and
`datahub-frontend-secret` is never stored.

Not ported: everything needing a running DataHub (UI, GraphQL, ingestion, lineage, tags) or running sample apps (HTTP
200, metrics content, Backstage API). They belong in `make test-live` once the apps are activated.

## Verification Strategy

- 22 pass, 6 xfail. A renamed Python route, a changed Ingress host, a DORA annotation, a catalog tag, the DataHub DB
  user, and removed GMS limits each failed the matching test; restored.
