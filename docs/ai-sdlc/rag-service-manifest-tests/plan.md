# Plan: rag-service BDD feature becomes manifest checks plus live checks

KL-19. `rag-service.feature` (11 scenarios) ran against a live cluster via kubectl and HTTP, with Weaviate and an
indexed corpus. It is not a unit-level feature: it never ran in CI, and skipped when the cluster was missing.

Split by what each scenario actually checks:
- Static facts about the deployment, service, ingress, ConfigMap, resources and security context become
  `tests/unit/test_rag_service_manifests.py` (13 tests). Beyond the old scenarios, it cross-checks the files against
  each other and the code: service selector matches pod labels, `targetPort` is a named container port, ingress backend
  is the service, every ConfigMap key the Deployment reads exists, every env var is read by `app/main.py`, probe
  paths are served by the app, metrics port and path match.
- The query logic, health, readiness and stats are already covered by `extensions/ai/services/rag/tests` (17 tests).
- Live-only claims (health 200 over the network, retrieval under 500 ms, a relevant result for a real question) need
  an indexed Weaviate; they belong to `make test-live`, not to a unit tier. Not ported; tracked under KL-19.

Discrepancy resolved in favour of the manifest: the old scenario expected `readOnlyRootFilesystem` false, but the
manifest sets it true (with a /tmp volume). The test asserts true; the old scenario was wrong, and could not have
passed against a deployment built from this manifest.

## Verification Strategy

- 13 pass. Mutating the manifests (replicas 2 to 1, readOnlyRootFilesystem true to false, `targetPort` renamed, a
  ConfigMap key renamed) failed four tests; restored.
