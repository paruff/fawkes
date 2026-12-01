"""No credential is committed under platform/apps; each cluster generates its own (#1797)."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APPS = ROOT / "platform/apps"
SCRIPT = ROOT / "scripts/store-secrets.sh"


def test_no_placeholder_credentials() -> None:
    hits = [str(p) for p in APPS.rglob("*") if p.is_file() and "CHANGE_ME_" in p.read_text(errors="ignore")]
    assert hits == []


def test_no_plaintext_database_or_webhook_secret() -> None:
    files = [*APPS.glob("postgresql/*.yaml"), *APPS.glob("tekton/*.yaml")]
    committed = [
        f"{path.name}: {doc['metadata']['name']}"
        for path in files
        for doc in yaml.safe_load_all(path.read_text())
        if isinstance(doc, dict) and doc.get("kind") == "Secret" and (doc.get("data") or doc.get("stringData"))
    ]
    assert committed == []


def test_every_secret_the_database_cluster_reads_is_stored() -> None:
    cluster = (APPS / "postgresql/db-shared-dev-cluster.yaml").read_text()
    wanted = set(re.findall(r"(?:secret|passwordSecret):\s*\n\s*name: (\S+)", cluster))
    stored = set(re.findall(r"^store \S+ (\S+) ", SCRIPT.read_text(), re.MULTILINE))
    assert len(wanted) > 10
    assert wanted | {"github-webhook-secret", "grafana-admin"} <= stored
