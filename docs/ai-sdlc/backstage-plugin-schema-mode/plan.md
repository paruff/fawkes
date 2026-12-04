# Plan: Backstage plugin tables go in schemas, not databases

Fixes a regression from the Postgres wiring (paruff/fawkes#2654, goal #2636).
After it synced, the new Backstage pod never became Ready: every plugin failed
with `CREATE DATABASE "backstage_plugin_app" - permission denied`, because
Backstage's default `pluginDivisionMode: database` needs CREATEDB and
`backstage_user` only owns `backstage_db`. The old pod kept serving, so the
rollout stalled and the app showed Degraded.

## Verification Strategy

- Red (observed): new pod `0/1`, readiness 503, the permission-denied error above;
  ArgoCD `backstage` Synced/Degraded.
- Privilege check (observed): `backstage_user` owns `backstage_db` and has CREATE
  on it, so per-plugin schemas are permitted; `rolcreatedb` is false.
- Green after ArgoCD syncs: pod `1/1`, ArgoCD `backstage` Healthy,
  `make validate-plane-portal` passes the PostgreSQL check and the catalog still
  lists its templates and components.
- Rollback: revert this PR and #2654 together to return to in-memory SQLite.
