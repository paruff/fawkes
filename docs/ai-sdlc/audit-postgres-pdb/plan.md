# Plan: let nodes drain with a single Postgres instance

From the repository audit of 2026-11-28 (finding 4).

## Approach

Set `enablePDB: false` while `db-shared-dev` has one instance.

## Verification Strategy

- `pytest tests/unit/test_postgres_single_instance_pdb.py`.
- `kubeconform` and the Argo CD render check (pre-commit).
- Field checked against the CRD in the pinned chart (cloudnative-pg 0.29.2).
