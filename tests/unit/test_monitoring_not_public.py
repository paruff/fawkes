"""Monitoring UIs stay off the public load balancer and no Grafana password is in Git (#1804)."""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
PROM_APP = ROOT / "platform/apps/prometheus/prometheus-application.yaml"
SCRIPT = ROOT / "scripts/bootstrap-secrets.sh"


def helm_values() -> dict:
    spec = yaml.safe_load(PROM_APP.read_text())["spec"]
    source = spec.get("source") or spec["sources"][0]
    return yaml.safe_load(source["helm"]["values"])


@pytest.mark.parametrize("component", ["prometheus", "alertmanager", "grafana"])
def test_no_ingress(component: str) -> None:
    assert not helm_values()[component].get("ingress", {}).get("enabled", False)


def test_grafana_password_comes_from_a_secret() -> None:
    grafana = helm_values()["grafana"]
    assert "adminPassword" not in grafana
    assert grafana["admin"]["existingSecret"] == "grafana-admin"


def run_script(tmp_path: Path, secret_exists: bool) -> str:
    """Run the bootstrap script against a stub kubectl and return what it was asked to do."""
    log = tmp_path / "kubectl.log"
    stub = tmp_path / "kubectl"
    stub.write_text(
        "#!/usr/bin/env bash\n"
        f'echo "$*" >> "{log}"\n'
        f'if [[ "$*" == *"get secret"* ]]; then exit {0 if secret_exists else 1}; fi\n'
    )
    stub.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"}
    subprocess.run(["bash", str(SCRIPT)], env=env, check=True, capture_output=True, text=True)
    return log.read_text()


def test_script_creates_missing_grafana_secret(tmp_path: Path) -> None:
    assert "create secret generic grafana-admin" in run_script(tmp_path, secret_exists=False)


def test_script_never_overwrites_a_secret(tmp_path: Path) -> None:
    assert "create secret" not in run_script(tmp_path, secret_exists=True)


def test_grafana_releases_its_volume_before_the_new_pod_starts() -> None:
    # The volume is ReadWriteOnce: a rolling update deadlocks on it.
    assert helm_values()["grafana"]["deploymentStrategy"]["type"] == "Recreate"
