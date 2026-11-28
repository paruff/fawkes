"""No credential is committed under platform/apps; each cluster generates its own (#1797)."""

import os
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APPS = ROOT / "platform/apps"
SCRIPT = ROOT / "scripts/bootstrap-secrets.sh"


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


def test_script_creates_every_secret_the_database_cluster_reads(tmp_path: Path) -> None:
    cluster = (APPS / "postgresql/db-shared-dev-cluster.yaml").read_text()
    wanted = set(re.findall(r"(?:secret|passwordSecret):\s*\n\s*name: (\S+)", cluster))
    log = tmp_path / "kubectl.log"
    stub = tmp_path / "kubectl"
    stub.write_text(f'#!/usr/bin/env bash\necho "$*" >> "{log}"\n[[ "$*" != *"get secret"* ]]\n')
    stub.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"}
    subprocess.run(["bash", str(SCRIPT)], env=env, check=True, capture_output=True, text=True)

    created = set(re.findall(r"create secret generic (\S+)", log.read_text()))
    assert len(wanted) > 10
    assert wanted | {"github-webhook-secret", "grafana-admin"} <= created
