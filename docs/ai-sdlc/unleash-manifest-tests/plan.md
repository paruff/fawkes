# Plan: unleash BDD feature becomes manifest checks

KL-19. `feature-flags-unleash.feature` (12 scenarios) described a running Unleash with 2 ready replicas, flag
creation, a 25% gradual rollout and OpenFeature evaluation. Unleash is in `platform/apps-deferred`, so none of it could
run; the steps instead asserted that words like "openfeature" or "rollout" appeared in the ADR. They also named a
database cluster `db-unleash-dev`, which does not exist (the platform uses the shared `db-shared-dev`).

Change: `tests/unit/test_unleash_manifests.py` checks the facts that hold now: expected resources, 2 replicas and a pinned
image, sync-wave after the database, the DB host resolving to the shared cluster's read-write service, that cluster
creating the `unleash` database and role, credentials coming from the provisioned `db-unleash-credentials` secret
(sealed secret and `store-secrets.sh` both exist), security context and limits, probes, Service/Ingress/TLS routing,
and metrics enabled, scraped on the path Unleash serves, with a ServiceMonitor that selects the Service.

Found, not fixed: `unleash-secret` commits placeholder `changeme-...` admin password and admin API tokens. Activating
the app as is would deploy with publicly known credentials. Pinned as a strict `xfail` so the fix (ExternalSecret from
OpenBao) turns it green.

Not ported: behavioural scenarios against a running server (rollout distribution, restart persistence, OpenFeature SDK,
401 without a token). They belong in `make test-live` when Unleash is activated.

## Verification Strategy

- 11 pass, 1 xfail. Mutating the manifest (DB host, metrics path, replicas, secret name) failed four tests; restored.
