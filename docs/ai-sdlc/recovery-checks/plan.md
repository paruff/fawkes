# Plan: prove backups restore and alerts reach Slack, on a schedule (#3486)

| | |
|---|---|
| Issue | #3486, part of #3415 |
| Track | `duet` for the plan, tests and workflows. Applying anything to a cluster is the owner's. |
| Planned by | Claude Code, Opus 5.5 |
| Sign-off | @paruff: D1 to D4 option 1, in Slack on 22 Dec 2026 |

## Objective

A scheduled run shows that the platform can recover, not only that it runs:

1. **Backups restore.** The latest backup of the shared Postgres cluster and of OpenBao restores into a throwaway place, and data written before the backup is readable after it.
2. **Alerts arrive.** A test alert leaves Alertmanager, reaches the Slack alert channel and resolves.

Both write a suite report, so they show on the status page (#3417).

## Where things stand (main, 22 Dec 2026)

- **Postgres.** The shared cluster (`platform/apps/postgresql/db-shared-dev-cluster.yaml`) has **no `backup:` section**. CloudNativePG takes no backups today, on either cluster. Object-store backups appear only as examples in `platform/apps/postgresql/README.md` and in a deferred app.
- **OpenBao.** No snapshot job exists. The operations runbook (`docs/runbooks/epic-1-platform-operations.md`) says to back up its data volume "with your volume backup tool".
- **AKS disks.** `infra/azure` has an Azure Backup vault and a disk backup policy (`module.backup`), and the AKS storage classes tag disks `backup: "true"`. Whether the Postgres and OpenBao disks are actually in that policy is not checked here.
- **k3s-lan.** Nothing backs up Postgres or OpenBao.
- **Alerts.** Alertmanager has two Slack receivers, `#platform-alerts` and `#platform-oncall` (`platform/apps/prometheus/prometheus-application.yaml`), reading the webhook from Secret `alertmanager-slack-webhook`. That Secret's ExternalSecret is not synced on k3s-lan (#3447), so alerts can't reach Slack from there today.
- **Existing alert script.** `tests/alerting/` has one script, `trigger-test-alerts.sh`, which posts to the Smart Alerting service, not Alertmanager. Nothing checks Alertmanager to Slack.

So the restore check has nothing to restore yet. Taking backups comes first.

## Decisions for the owner

- **D1. How Postgres is backed up.**
  - Option 1: CloudNativePG's object-store backups (Barman) to a blob container, Azure on AKS and an S3-compatible bucket on k3s-lan. The restore check creates a new `Cluster` from the latest backup in a throwaway namespace.
  - Option 2: volume snapshots, using the Azure Backup vault on AKS. There's nothing equivalent on k3s-lan.
  - Recommendation: option 1. It's the operator's own path, works on both clusters, and the restore is one manifest.
- **D2. How OpenBao is backed up.**
  - Option 1: a scheduled `bao operator raft snapshot save` to the same store as D1. It needs a token with snapshot rights from OpenBao itself.
  - Option 2: volume snapshots of its data disk.
  - Recommendation: option 1. A raft snapshot restores into a throwaway OpenBao and can be read back, while a disk snapshot can't be checked without a second unseal key.
- **D3. Which cluster runs the restore first.** The issue suggests k3s-lan. Recommendation: k3s-lan, into namespace `restore-check`, deleted at the end of each run.
- **D4. The alert check.**
  - Is a labelled test message in `#platform-alerts` acceptable? Recommendation: yes. The alert carries `test="true"`, and the same run resolves it.
  - How the run confirms delivery:
    - Option 1: read Alertmanager's `alertmanager_notifications_total` and `alertmanager_notifications_failed_total` for the Slack integration. That proves Slack accepted the message, with no Slack token.
    - Option 2: read the channel with a Slack bot token.
  - Recommendation: option 1. Then run on AKS first, because the webhook Secret isn't synced on k3s-lan.

- **D5. OpenBao backups, again (Slack question 6, 23 Dec 2026).** D2 option 1 assumed integrated Raft, but OpenBao
  here runs the `pebbledb` backend (`platform/apps/openbao/openbao-application.yaml`). OpenBao's storage docs give
  snapshots only for Raft and recommend offline backups for other backends; the 2.7 release notes add pebbledb with no
  snapshot support. So task 3 waits for this decision.
  - Option 1: a nightly CronJob scales OpenBao to 0, tars the pebbledb directory to the cluster's backup container
    and scales it back. A minute or two of downtime; External Secrets keeps existing Secrets meanwhile.
  - Option 2: move to single-node integrated Raft (a one-time offline `bao operator migrate` per cluster), then
    online `bao operator raft snapshot save` as planned.
  - Option 3: volume snapshots (D2 option 2): AKS only.
  - Recommendation: option 1.
- **D6. Where the unseal key's off-cluster copy lives.** A backup can't be read without the static unseal key, and
  today only Secret `openbao/openbao-unseal-key` holds it (#2467).
  - Option 1: an Azure Key Vault secret per cluster, written by hand once, readable only by the owner.
  - Option 2: a separate private container in the platform backup storage account (#3559). It's simpler, but anyone
    who can read the backups can then read the key.
  - Recommendation: option 1, so the backups and the key are never in one place.

## Tasks (each PR under 5 files)

| # | Task | Depends on |
|---|---|---|
| 1 | This plan | |
| 2 | Postgres backups per D1: `backup:` and a `ScheduledBackup` on the shared cluster, with the store credentials through External Secrets. Test first: a unit test over the manifest. | D1, owner applies the store |
| 3 | OpenBao snapshots per D5 and D6: a CronJob plus its RBAC, with a unit test | D5, D6 |
| 4 | Restore check: a script that restores into `restore-check`, reads a canary row and a canary secret written before the backup, then deletes everything. Unit tests run it against fakes. | 2, 3 |
| 5 | Alert check: a script that posts a labelled test alert to Alertmanager's API, waits for the Slack notification counter to move with no failure, then resolves the alert. Unit tests run it against a fake Alertmanager. | D4 |
| 6 | Scheduled workflow(s) running 4 and 5 and writing suite reports (`recovery-restore`, `recovery-alerts`). This is a workflow change and needs owner approval. | 4, 5 |

## Verification Strategy

- Unit tests for each manifest and script, red before and green after.
- One restore run that reads a row written before the backup (the issue's first check).
- One test alert that shows in `#platform-alerts` and resolves (the second check).
- Both on a schedule and on the status page (the third check).

## Progress

- 22 Dec 2026: the owner picked option 1 for D1 to D4. CloudNativePG here is 1.30, whose built-in object-store backup is deprecated and removed in 1.32, so task 2 uses the Barman Cloud Plugin. Where each cluster's backup store lives is open (question 5 in Slack): the `backup-staging` account only accepts the AKS subnet.
- 22 Dec 2026: task 5, `scripts/check-alert-delivery.py` with `tests/unit/test_check_alert_delivery.py` against a fake Alertmanager. Not yet run against a real Alertmanager; that comes with task 6.
- 22 Dec 2026: task 4 (Postgres part), `scripts/check-postgres-restore.py` with `tests/unit/test_check_postgres_restore.py` against a fake kubectl. It writes a canary row, takes an on-demand plugin Backup, restores into `restore-check` and reads the row back. It can run only once task 2 is in. The OpenBao part follows task 3.
- 23 Dec 2026: the owner picked option 1 for question 5. Task 2, first part: Terraform for the platform backups storage account (`infra/terraform/modules/azure/backup`), a private container per cluster (`aks`, `k3s-lan`), reachable from the AKS subnet and the LAN's address only, with `tests/unit/test_azure_platform_backups.py`. Next: the Barman Cloud Plugin install, then each cluster's `ObjectStore` and credentials, created by that cluster's setup.
- 23 Dec 2026: task 2, second part: the Barman Cloud Plugin (chart 0.9.0, image v0.16.0) as an Application in the operator's namespace, sync wave -4, listed in the platform-applications ApplicationSet (`tests/unit/test_barman_cloud_plugin.py`). The ApplicationSet is in `platform/bootstrap/`, which Argo CD doesn't sync, so it takes `kubectl apply -k platform/bootstrap` on each cluster. Next: each cluster's `ObjectStore` and the shared cluster's `plugins` and `ScheduledBackup`.
- 23 Dec 2026: task 2, third part: `scripts/create-backup-store.sh <storage account> <aks|k3s-lan>` makes each cluster's `ObjectStore` (`fawkes/db-shared-backups`, its own container, 14-day retention) and puts the account key in that cluster's OpenBao, because both clusters sync the same manifests (`tests/unit/test_create_backup_store.py`, against fake az, kubectl and put-secret). The ExternalSecret and the setup doc follow in the next PR. The shared cluster's `plugins` section and `ScheduledBackup` come only after both clusters have the store, because WAL archiving to a missing store fills the Postgres disk.
- 23 Dec 2026: task 2, fourth part: the `fawkes/db-shared-backups` ExternalSecret, listed as a hand-provided secret, and the setup step in `docs/MULTI_PROVIDER_SETUP.md` (`tests/unit/test_openbao_secrets.py`).
- 23 Dec 2026: task 3 is on hold. OpenBao uses `pebbledb`, so raft snapshots (D2 option 1) don't apply. D5 and D6 are asked in Slack as question 6.
- 23 Dec 2026: task 3 (D5 option 1, owner's pick): `platform/apps/openbao-secrets/openbao-backup.yaml` adds a nightly CronJob (01:30 UTC). It scales OpenBao to 0, a pod tars the data volume to the cluster's container under `openbao/`, and OpenBao is scaled back to 1 on success or failure. The OpenBao Application ignores `/spec/replicas` so self-heal doesn't undo the scale-down mid-copy. The tests in `tests/unit/test_openbao_secrets.py` run the job script against a fake kubectl. It hasn't run on a cluster yet (unverified), and the restore check (task 4's OpenBao part) comes next.
- 23 Dec 2026: task 4 (OpenBao part): `scripts/check-openbao-restore.py` with `tests/unit/test_check_openbao_restore.py` against a fake kubectl. It writes a canary to `secret/recovery-canary`, runs the backup Job from the task 3 CronJob, starts a throwaway OpenBao pod in `openbao` on the downloaded copy with the cluster's unseal key, and reads the canary back as secrets-writer. Not yet run against a cluster (unverified); it needs task 3 (the CronJob) merged first.
- 23 Dec 2026: D6 (owner's pick on question 7): `infra/terraform/modules/azure/backup/keyvault.tf` adds the unseal-key Key Vault (RBAC, purge protection, LAN address only, no role or secret in Terraform). The copy and restore steps are in `docs/runbooks/epic-1-platform-operations.md`; `tests/unit/test_unseal_key_vault.py` checks both. The az steps are unverified until the owner's first copy.
- 23 Dec 2026: task 2, last part, as a draft that merges only after both clusters have ObjectStore `db-shared-backups`: the shared cluster's `plugins` section (WAL to that store) and a nightly `ScheduledBackup` through the plugin (`tests/unit/test_postgres_backups.py`). WAL archiving to a missing store keeps WAL on the Postgres disk until it fills.
- 24 Dec 2026: the owner picked option 2 for #3559 question 2. Storage logging on the platform backups account (AZU-0057) is accepted for now, with the reason above the account; `tests/unit/test_azure_platform_backups.py` checks the ignore and its reason. Add a diagnostic setting once the platform has a Log Analytics workspace.
- 24 Dec 2026: task 3 fix. The `openbao-backups` ExternalSecret didn't sync on either cluster, because the `openbao` ClusterSecretStore didn't allow the `openbao` namespace. It does now, and `tests/unit/test_openbao_secrets.py` checks that every ExternalSecret's namespace is allowed.
- 25 Dec 2026: task 3 fix. The first nightly OpenBao backup on AKS failed (KubeJobFailed alert, 25 Dec). The job waited only for the tar pod to reach Succeeded, so a failed tar kept OpenBao stopped for the full 15-minute wait. It now polls the pod's phase and stops at Failed too, printing the tar pod's log (`tests/unit/test_openbao_secrets.py`). Why the tar failed is not yet known (unverified); that needs the job's log from the cluster.
- 25 Dec 2026: task 3 and 4 fix, the cause. The `azure-cli` image has no `tar`, only `bsdtar`, so the backup and the restore check could never work. Both now use `bsdtar`, and the backup holds only `pebbledb`, because the restore pod can't set the time on a volume root it doesn't own. Archive, upload, download and restore were run in that image, as uid 100, against a local storage emulator, with identical contents. A run on AKS is still to do (unverified).
- 25 Dec 2026: task 4 fix, after the first run on AKS. The backup job completed and uploaded `openbao/20261225T124304Z.tar.gz`, but the restored copy could not read the unseal key: the check's pod lacked the `fsGroup` the live pod has. With it, that backup unsealed on AKS and the canary written before it was read back. That run used the script's restore steps only; a full run with this fix is still to do.
- 25 Dec 2026: task 3, two ways a backup could leave OpenBao stopped. A stuck tar pod is now deleted before OpenBao starts, because it holds the data volume. A job that is told to stop starts OpenBao first, and one that is killed runs once more (`podFailurePolicy`), which starts it at the end. Not covered: a lost node, where the retry waits until Kubernetes gives up on the old pod and the 30-minute limit may come first; then `kubectl -n openbao scale statefulset openbao --replicas=1`.
- 26 Dec 2026: task 4 (OpenBao part), `scripts/check-openbao-restore.py` now requires `--context`, so a run can't land on whichever cluster is current. Before this change the check passed on AKS (25 Dec) and k3s-lan (26 Dec), both by hand (#3486).
- 26 Dec 2026: task 6 (owner's pick on question 1, option 1): `.github/workflows/recovery-checks.yml`, nightly at 23:45 UTC on the LAN runner, with `tests/unit/test_recovery_checks_workflow.py`. Job `restore` runs the OpenBao and Postgres restore checks on k3s-lan (`LAN_K3S_KUBECONFIG`, D3); OpenBao stops for about a minute each night. Job `alerts` runs the alert check on AKS (`GOLDEN_PATH_KUBECONFIG`, D4). One suite, `recovery-checks`, with a row per environment, because `scripts/nightly-issues.py` maps one suite to one workflow; publish-platform-status and nightly-issues follow it. Unverified: whether the LAN account may do what the restore checks do (each job's "Check permissions" step names what is missing), and neither the Postgres check nor the alert check has run against a cluster yet.
- 26 Dec 2026 (#3700): `create-backup-store.sh` now stops before reading the key or changing anything when the kubectl context's nodes don't match its `aks|k3s-lan` argument, with the same node-label check as `create-cluster-issuer.sh` (#3742); `tests/unit/test_create_backup_store.py` covers both wrong-context cases. `put-secret.sh` has the same gap on its own: it writes to OpenBao in whatever the current context is and takes no cluster argument. Here it runs only after the new check, so it needs no new argument.
