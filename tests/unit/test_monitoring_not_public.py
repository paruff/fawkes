"""Monitoring UIs stay off the public load balancer and no Grafana password is in Git (#1804)."""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
PROM_APP = ROOT / "platform/apps/prometheus/prometheus-application.yaml"
SCRIPT = ROOT / "scripts/store-secrets.sh"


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


def test_grafana_password_is_stored_in_openbao_and_synced() -> None:
    assert "store monitoring grafana-admin " in SCRIPT.read_text()
    secrets = (ROOT / "platform/apps/openbao-secrets/externalsecrets.yaml").read_text()
    assert "{name: grafana-admin, namespace: monitoring}" in secrets


def test_grafana_releases_its_volume_before_the_new_pod_starts() -> None:
    # The volume is ReadWriteOnce: a rolling update deadlocks on it.
    assert helm_values()["grafana"]["deploymentStrategy"]["type"] == "Recreate"
