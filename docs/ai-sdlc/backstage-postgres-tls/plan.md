# Plan: Backstage connects to PostgreSQL over verified TLS

Traces to [#2824](https://github.com/uFawkes/fawkes/issues/2824), which makes the shared Postgres cluster refuse
clients without TLS. On 2026-12-24 every Backstage connection was plaintext on both `fawkes-dev-aks` and `k3s-lan`,
so Backstage has to change first.

## Change

- `backend.database.connection.ssl.ca` reads the cluster's CA certificate, so Backstage encrypts the connection and
  checks the server's identity.
- The pod mounts only `ca.crt` from Secret `db-shared-dev-ca`. That Secret also holds the CA's private key.

## Verification Strategy

- Red, then green: `test_backstage_verifies_the_postgres_server_certificate` in `tests/unit/test_backstage_values.py`.
- `helm template` with chart 2.11.0 renders the setting, the volume and the mount.
- Before merge: the Backstage 1.55.2 image, with the rendered config, becomes ready against a PostgreSQL 18 that
  rejects plaintext. The config without `ssl` does not.
- After Argo CD syncs, on each cluster: both Backstage pods are Ready, and this returns only `t`:

  ```sql
  select distinct s.ssl from pg_stat_activity a join pg_stat_ssl s using (pid) where a.usename = 'backstage_user';
  ```

- #2824 resumes only when that holds on both clusters.

## Known limit

Backstage reads the CA when it starts. CloudNativePG renews the CA before it expires (2027-03-01 on `fawkes-dev-aks`,
2027-03-08 on `k3s-lan`). Restart Backstage after each renewal, or new connections fail verification.

The `BackstagePostgresCAStale` alert is the reminder
([#3722](https://github.com/uFawkes/fawkes/issues/3722)); its text gives the restart steps. CloudNativePG 1.30 renews
the CA 7 days before it expires and keeps its key, so there are about 7 days to restart. No metric shows the CA's age,
so the alert watches for a change to Secret `db-shared-dev-ca`; any edit to it counts. Verification: red, then green, in
`tests/prometheus/backstage_postgres_ca_test.yml`; after Argo CD syncs, `fawkes:postgres_ca_changed:timestamp_seconds`
has one series on each cluster and the alert is quiet.

## Rollback

Revert the PR. Backstage goes back to plaintext, which works until #2824 lands.
