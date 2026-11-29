"""A one-instance Postgres cluster must not block node drains."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_single_instance_clusters_disable_the_pdb() -> None:
    clusters = [
        doc
        for path in sorted((ROOT / "platform" / "apps" / "postgresql").glob("*.yaml"))
        for doc in yaml.safe_load_all(path.read_text())
        if doc and doc.get("kind") == "Cluster" and doc.get("apiVersion", "").split("/")[0] == "postgresql.cnpg.io"
    ]
    assert clusters, "no CloudNativePG Cluster found"
    for cluster in clusters:
        if cluster["spec"]["instances"] == 1:
            assert cluster["spec"].get("enablePDB") is False, cluster["metadata"]["name"]
