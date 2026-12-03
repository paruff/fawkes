# Plan: let the scaffolder token resolve the template it runs

Follows [backstage-scaffolder-token](../backstage-scaffolder-token/plan.md), #2354. Creating a task made the
scaffolder read the template from the catalog with the caller's token, and the scaffolder-only token got a 403.

## Approach

Add `catalog.entity.read` for the catalog plugin to that token's access restrictions. It can still do nothing else.

## Verification Strategy

- `pytest tests/unit/test_backstage_scaffolder_token.py` (red first).
- After sync: `POST /api/scaffolder/v2/tasks` with the token no longer returns 403, and the catalog still refuses writes.
