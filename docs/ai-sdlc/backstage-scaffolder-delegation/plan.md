# Plan: let the scaffolder token reach the catalog

Follows [backstage-scaffolder-catalog-read](../backstage-scaffolder-catalog-read/plan.md), #2354. A catalog
read restricted to `catalog.entity.read` still returned `restricted and cannot be delegated`: Backstage
(`DefaultAuthService`) forwards a restricted static token only to a plugin whose restriction has no permission list.

## Approach

Make the catalog restriction plugin-wide on the scaffolder token. The owner chose this over a portal-only run.
It gives the token catalog write access as well, so it is removed when sign-in (#2190) lands.

## Verification Strategy

- `pytest tests/unit/test_backstage_scaffolder_token.py` (red first).
- After sync: `POST /api/scaffolder/v2/tasks` with the token returns a task id instead of a 403.
