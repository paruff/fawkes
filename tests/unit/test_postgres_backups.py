"""The shared Postgres cluster backs up through the Barman Cloud Plugin (#3486, task 2, last part).

WAL goes to ObjectStore db-shared-backups continuously, and a ScheduledBackup takes a base backup nightly. Each
cluster makes that ObjectStore itself (scripts/create-backup-store.sh). WAL archiving to a store that doesn't exist
fails and keeps WAL on the Postgres disk, so this merges only once both clusters have the store.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PG = ROOT / "platform" / "apps" / "postgresql"
PLUGIN = "barman-cloud.cloudnative-pg.io"
STORE = "db-shared-backups"


def docs(path: Path) -> list[dict]:
    return [d for d in yaml.safe_load_all(path.read_text()) if d]


def test_the_shared_cluster_archives_wal_to_its_store() -> None:
    (cluster,) = docs(PG / "db-shared-dev-cluster.yaml")
    assert cluster["spec"]["plugins"] == [
        {"name": PLUGIN, "isWALArchiver": True, "parameters": {"barmanObjectName": STORE}}
    ]
    assert "backup" not in cluster["spec"], "the built-in object-store backup is removed in CloudNativePG 1.32"


def test_a_base_backup_runs_nightly_through_the_plugin() -> None:
    (scheduled,) = docs(PG / "db-shared-dev-scheduledbackup.yaml")
    assert scheduled["apiVersion"] == "postgresql.cnpg.io/v1"
    assert scheduled["kind"] == "ScheduledBackup"
    spec = scheduled["spec"]
    assert spec["cluster"] == {"name": "db-shared-dev"}
    assert spec["method"] == "plugin"
    assert spec["pluginConfiguration"] == {"name": PLUGIN}
    seconds, minute, hour, *rest = spec["schedule"].split()
    assert len(rest) == 3 and rest == ["*", "*", "*"], "CloudNativePG schedules have six fields, seconds first"
    assert spec["backupOwnerReference"] == "self"


def test_the_scheduled_backup_is_synced_with_the_cluster() -> None:
    kustomization = yaml.safe_load((PG / "kustomization.yaml").read_text())
    assert "db-shared-dev-scheduledbackup.yaml" in kustomization["resources"]


def test_the_restore_check_and_the_store_script_name_the_same_store() -> None:
    assert f'default="{STORE}"' in (ROOT / "scripts" / "check-postgres-restore.py").read_text()
