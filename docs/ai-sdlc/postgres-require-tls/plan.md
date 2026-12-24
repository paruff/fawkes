# Plan: Postgres refuses clients without TLS

Traces to [#2824](https://github.com/uFawkes/fawkes/issues/2824). The shared cluster `db-shared-dev` offered TLS but
also accepted plaintext. Backstage was the only live client using plaintext;
[#3712](https://github.com/uFawkes/fawkes/pull/3712) moved it to TLS first.

## Change

- The four `pg_hba` client rules become `hostssl`.
- A last rule, `hostnossl all all all reject`, refuses plaintext. CloudNativePG appends `host all all all
  scram-sha-256` after our rules, and without the reject rule plaintext clients still get in through it.

## Live clients, 2026-12-24 after #3712

`pg_stat_ssl` joined with `pg_stat_activity`, sampled for 80 seconds on each cluster:

| Client | `fawkes-dev-aks` | `k3s-lan` |
| --- | --- | --- |
| Backstage (2 pods) | TLS 1.3 | TLS 1.3 |
| space-metrics (2 pods) | TLS 1.3 | TLS 1.3 |
| CloudNativePG metrics exporter | Local socket | Local socket |
| Replication | None connected (one instance) | None connected (one instance) |

SonarQube is configured for this database but runs on neither cluster, so its TLS state is unknown. Check it before
it is deployed again.

## Verification Strategy

- Red, then green: `test_client_connections_must_use_tls`, with its `xfail` removed. Deleting the reject rule fails it.
- Before merge: a PostgreSQL 18 with CloudNativePG's rule order refuses `sslmode=disable` and accepts
  `sslmode=require`. A server-side dry run accepts the Cluster on both clusters.
- After Argo CD syncs, on each cluster:
  - `select * from pg_hba_file_rules` shows the reject rule before the default, with no errors.
  - `psql "host=db-shared-dev-rw.fawkes.svc user=app dbname=app sslmode=disable"` is refused.
  - Backstage and space-metrics stay Ready.

## Rollback

Revert the PR. Argo CD restores the old rules, and Postgres reloads them without a restart.
