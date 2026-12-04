# Plan: Upgrade Weaviate and DataHub Extensions

Issue #2392: Upgrade Weaviate and DataHub extensions to latest stable versions.

## Scope

This PR upgrades two extension components:

### Weaviate (extensions/ai/)

- **Helm Chart**: 16.8.8 → **17.9.0**
- **App Version**: 1.24.1 → **1.41.0**
- **Registry**: docker.io → **cr.weaviate.io** (official Weaviate registry)
- **transformers-inference**: sentence-transformers-all-MiniLM-L6-v2 → **sentence-transformers-all-MiniLM-L6-v2-1.13.3** (pinned version)

### DataHub (extensions/data-platform/)

- **Helm Chart**: 0.4.26 → **1.1.13**
- **App Version**: head → **v1.9.0** (pinned, no longer using floating tag)
- **All images pinned to v1.9.0**: GMS, frontend, upgrade job
- **Values rewritten** for v1.x chart structure (proper global.datahub section)

No breaking changes to deployment topology (still PostgreSQL + an Elasticsearch-compatible search backend, no Kafka).

## Approach

1. Update ArgoCD Application manifests with new chart versions and image tags
2. Rewrite values.yaml for Weaviate to match v17.9.0 chart structure
3. Rewrite DataHub values for v1.x chart structure with global.datahub section
4. Pin all image tags to specific versions (no `head` or `latest`)

## Verification Strategy

- `pre-commit run --files extensions/ai/weaviate-application.yaml extensions/ai/weaviate/values.yaml extensions/data-platform/datahub-application.yaml` passes
- `pytest services/common/tests/test_database.py` passes (unrelated baseline)
- Kubeconform manifest validation passes (pre-commit hook)
- ArgoCD application render check passes (pre-commit hook)
- Schema changes validated against new chart versions via `helm template` dry-run
- Versions match targets in docs/ai-sdlc/version-currency/inventory.md
- No other raw-string session.execute() calls remain (validated by grep)
