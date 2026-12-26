"""Each cluster's Postgres backup store (#3486, task 2).

Both clusters sync the same manifests, but each writes its backups to its own container in the platform backup
storage account (aks or k3s-lan). So the ObjectStore isn't in git: scripts/create-backup-store.sh makes it on the
cluster it runs against, and puts the account key in that cluster's OpenBao, which External Secrets turns into the
Secret the ObjectStore reads.
"""

import shutil
import stat
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "create-backup-store.sh"
RESTORE_CHECK = ROOT / "scripts" / "check-postgres-restore.py"


def run(*args: str, cwd: Path | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(cwd / "create-backup-store.sh" if cwd else SCRIPT), *args],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_prints_an_object_store_for_this_clusters_container() -> None:
    result = run("fawkesplatbkp", "k3s-lan", "--print")
    assert result.returncode == 0, result.stderr
    store = yaml.safe_load(result.stdout)
    assert store["apiVersion"] == "barmancloud.cnpg.io/v1"
    assert store["kind"] == "ObjectStore"
    assert store["metadata"] == {"name": "db-shared-backups", "namespace": "fawkes"}
    config = store["spec"]["configuration"]
    assert config["destinationPath"] == "https://fawkesplatbkp.blob.core.windows.net/k3s-lan"
    assert config["azureCredentials"] == {
        "storageAccount": {"name": "db-shared-backups", "key": "AZURE_STORAGE_ACCOUNT"},
        "storageKey": {"name": "db-shared-backups", "key": "AZURE_STORAGE_KEY"},
    }
    assert store["spec"]["retentionPolicy"] == "14d"


def test_the_restore_check_reads_the_same_store() -> None:
    assert 'parser.add_argument("--object-store", default="db-shared-backups")' in RESTORE_CHECK.read_text()


@pytest.mark.parametrize(
    "args",
    [("fawkesplatbkp", "staging"), ("Fawkes-Bkp", "aks"), ("fawkesplatbkp",), ("bad/name", "aks", "--print")],
)
def test_refuses_anything_but_an_account_name_and_aks_or_k3s_lan(args: tuple[str, ...]) -> None:
    result = run(*args)
    assert result.returncode == 2
    assert "Usage" in result.stderr


def _fake_kubectl(log: Path, applied: Path) -> str:
    # Answers the AKS node-label check like create-cluster-issuer.sh's test (#3742): AKS nodes only when AKS_NODES is set.
    return (
        f'echo "kubectl $*" >> {log}\n'
        'if [[ "$1" == get && "$2" == nodes ]]; then [[ -n "${AKS_NODES:-}" ]] && echo node/aks-1; exit 0; fi\n'
        f"cat > {applied}\n"
    )


def _fake(path: Path, body: str) -> None:
    path.write_text("#!/usr/bin/env bash\n" + body)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def test_stores_the_key_from_stdin_then_applies_the_store(tmp_path: Path) -> None:
    scripts, bin_dir, log = tmp_path / "scripts", tmp_path / "bin", tmp_path / "log"
    scripts.mkdir()
    bin_dir.mkdir()
    shutil.copy(SCRIPT, scripts)
    _fake(scripts / "put-secret.sh", f'echo "put $* stdin=$(cat)" >> {log}\n')
    _fake(bin_dir / "az", f'echo "az $*" >> {log}\necho fake-key\n')
    _fake(bin_dir / "kubectl", _fake_kubectl(log, tmp_path / "applied.yaml"))
    env = {"PATH": f"{bin_dir}:/usr/bin:/bin", "HOME": str(tmp_path), "AKS_NODES": "1"}
    result = run("fawkesplatbkp", "aks", cwd=scripts, env=env)
    assert result.returncode == 0, result.stderr
    lines = log.read_text().splitlines()
    assert lines[0] == "kubectl get nodes -l kubernetes.azure.com/cluster -o name"
    assert lines[1] == "az storage account keys list --account-name fawkesplatbkp --query [0].value --output tsv"
    assert lines[2] == (
        "put fawkes db-shared-backups AZURE_STORAGE_ACCOUNT=fawkesplatbkp AZURE_STORAGE_KEY=- stdin=fake-key"
    )
    assert lines[3] == "kubectl apply -f -"
    applied = yaml.safe_load((tmp_path / "applied.yaml").read_text())
    assert applied["spec"]["configuration"]["destinationPath"].endswith("/aks")
    assert "fake-key" not in result.stdout + result.stderr


def test_stops_before_applying_when_the_key_cannot_be_read(tmp_path: Path) -> None:
    scripts, bin_dir, log = tmp_path / "scripts", tmp_path / "bin", tmp_path / "log"
    scripts.mkdir()
    bin_dir.mkdir()
    shutil.copy(SCRIPT, scripts)
    _fake(scripts / "put-secret.sh", f'echo "put $*" >> {log}\n')
    _fake(bin_dir / "az", "exit 1\n")
    _fake(bin_dir / "kubectl", _fake_kubectl(log, tmp_path / "applied.yaml"))
    env = {"PATH": f"{bin_dir}:/usr/bin:/bin", "HOME": str(tmp_path), "AKS_NODES": "1"}
    result = run("fawkesplatbkp", "aks", cwd=scripts, env=env)
    assert result.returncode != 0
    assert "put " not in log.read_text()
    assert "apply" not in log.read_text()


@pytest.mark.parametrize(("cluster", "aks_context"), [("k3s-lan", True), ("aks", False)])
def test_refuses_the_wrong_clusters_context_before_any_change(tmp_path: Path, cluster: str, aks_context: bool) -> None:
    # 2026-12-24 (#2629): a script run in the wrong context changed the other cluster. Check before reading the key.
    scripts, bin_dir, log = tmp_path / "scripts", tmp_path / "bin", tmp_path / "log"
    scripts.mkdir()
    bin_dir.mkdir()
    shutil.copy(SCRIPT, scripts)
    _fake(scripts / "put-secret.sh", f'echo "put $*" >> {log}\n')
    _fake(bin_dir / "az", f'echo "az $*" >> {log}\necho fake-key\n')
    _fake(bin_dir / "kubectl", _fake_kubectl(log, tmp_path / "applied.yaml"))
    env = {"PATH": f"{bin_dir}:/usr/bin:/bin", "HOME": str(tmp_path), "AKS_NODES": "1" if aks_context else ""}
    result = run("fawkesplatbkp", cluster, cwd=scripts, env=env)
    assert result.returncode == 1
    assert "switch to" in result.stderr
    assert log.read_text().splitlines() == ["kubectl get nodes -l kubernetes.azure.com/cluster -o name"]
