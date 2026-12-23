"""The platform storage classes and backup vaults exist as the repo declares them, on AKS (read-only).

Replaces the non-mutating scenarios of tests/bdd/features/azure_storage.feature. Skips off AKS. Run with
`make test-live`.
"""

import json
import subprocess
from functools import cache
from pathlib import Path

import pytest
import yaml

pytestmark = pytest.mark.smoke

ROOT = Path(__file__).resolve().parents[2]
STORAGE = ROOT / "platform/apps/storage"
CLASSES = ["azure-disk-premium", "azure-disk-standard", "azure-file"]


@cache
def kubectl(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=60))


@cache
def require_aks() -> None:
    nodes = kubectl("get", "nodes")["items"]
    if not all(n["spec"].get("providerID", "").startswith("azure://") for n in nodes):
        pytest.skip("not an AKS cluster")


@pytest.mark.parametrize("name", CLASSES)
def test_storage_class_matches_the_repo(name: str) -> None:
    require_aks()
    want = yaml.safe_load((STORAGE / f"{name}-storageclass.yaml").read_text())
    live = kubectl("get", "storageclass", name)
    for key in ("provisioner", "reclaimPolicy", "allowVolumeExpansion", "volumeBindingMode"):
        assert live.get(key) == want.get(key), key
    assert want["parameters"].items() <= live["parameters"].items()


@cache
def require_azure_login() -> None:
    """The Azure plane needs an `az` session; the AKS smoke workflow logs in to kubectl only (#3485)."""
    if subprocess.run(["az", "account", "show"], check=False, capture_output=True, timeout=60).returncode != 0:
        pytest.skip("no Azure CLI login in this run, so the vaults can't be listed (#3485)")


def test_backup_vaults_exist() -> None:
    require_aks()
    require_azure_login()
    listed = subprocess.check_output(["az", "resource", "list", "--query", "[].type", "-o", "json"], timeout=120)
    types = {t.lower() for t in json.loads(listed)}  # Azure resource types are case-insensitive
    assert {"microsoft.recoveryservices/vaults", "microsoft.dataprotection/backupvaults"} <= types


@pytest.mark.xfail(
    strict=True,
    reason="The VolumeSnapshotClass is left out of the storage kustomization because generic clusters lack the CRD, "
    "but AKS has it, so on AKS no snapshot class exists and volume snapshots cannot be taken (#2854).",
)
def test_disk_snapshot_class_exists_on_aks() -> None:
    require_aks()
    want = yaml.safe_load((STORAGE / "azure-disk-volumesnapshotclass.yaml").read_text())
    assert kubectl("get", "volumesnapshotclass", want["metadata"]["name"])
