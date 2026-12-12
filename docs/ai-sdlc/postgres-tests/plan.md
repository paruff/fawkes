# Plan: postgresql BDD feature becomes manifest and live checks

KL-19, paruff/fawkes#2699. `postgresql-deployment.feature` (5 scenarios) described a 3-node HA cluster with failover,
TLS, backup/restore and read-only replicas; every assertion in its steps was commented out. The platform runs one shared
single-instance cluster, `db-shared-dev`, by design.

- `tests/unit/test_postgres_shared_cluster.py` (CI): roles, databases, managed roles and `store-secrets.sh` logins
  agree; SCRAM only; default storage class; PodMonitor on.
- `tests/smoke/test_postgres.py` (`make test-live`, read-only): healthy, roles reconciled, PVCs bound, `SHOW ssl` on.

Found, not fixed: `pg_hba` uses `host`, not `hostssl`, so TLS is optional. Strict `xfail`, paruff/fawkes#2824.

Not ported: failover and read-only replicas (one instance; failover would mutate a shared cluster); backup/PITR (none on
dev, the README marks it production-only).

## Verification Strategy

- `fawkes-dev-aks`: 21 pass, 1 xfail. CNPG is not on `k3s-lan`; the LAN gate does not run this file.
- Red: renamed role Secret, changed user in `store-secrets.sh`, `md5` in `pg_hba`: each failed its unit test; smoke
  tests all failed with `NS = "monitoring"`. Restored.
