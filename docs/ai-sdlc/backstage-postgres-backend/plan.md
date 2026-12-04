# Plan: Backstage persists its catalog in PostgreSQL

Traces to paruff/fawkes#2629 and #2636. On `fawkes-dev-aks` Backstage runs on the
image's in-memory SQLite (no `backend.database` in its config, no `POSTGRES_*`
env), so the catalog is lost on every restart. `backstage_db` and
`backstage_user` already exist on the shared CNPG cluster `db-shared-dev`, and the
`db-backstage-credentials` Secret (ExternalSecret) carries host, port, user,
password and dbname. This wires them in.

## Verification Strategy

- Red (observed): `make validate-plane-portal` fails "Backstage is not wired to
  PostgreSQL (no POSTGRES_HOST)".
- Green after ArgoCD syncs the merge: the Backstage pod is Ready, the validator's
  PostgreSQL check passes, and the catalog still lists the 3 templates and 4
  components (re-ingested into the database).
- Restart check: `kubectl rollout restart deploy/backstage -n fawkes`; the catalog
  is populated again without waiting for a fresh GitHub ingest.
- Rollback: revert this PR; the pod returns to in-memory SQLite.
