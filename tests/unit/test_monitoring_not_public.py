"""Monitoring UIs stay off the public load balancer unless they meet the #2437 rule; no Grafana password is in Git (#1804)."""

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


@pytest.mark.parametrize("component", ["prometheus", "alertmanager"])
def test_no_ingress(component: str) -> None:
    """Neither has a sign-in of its own, so both stay closed (#2437)."""
    assert not helm_values()[component].get("ingress", {}).get("enabled", False)


def test_grafana_ingress_only_with_https_and_github_sign_in() -> None:
    """The owner's rule (#2437, 2026-12-11): an ingress needs all four of these."""
    grafana = helm_values()["grafana"]
    if not grafana.get("ingress", {}).get("enabled", False):
        return
    ini = grafana["grafana.ini"]
    # 1. HTTPS with a trusted certificate; plain HTTP redirects.
    ingress = grafana["ingress"]
    assert ingress["tls"], "no TLS"
    assert ingress["annotations"]["cert-manager.io/cluster-issuer"] == "letsencrypt-prod"
    assert ingress["annotations"]["nginx.ingress.kubernetes.io/ssl-redirect"] == "true"
    # 2. Every page needs a GitHub sign-in from the allowed org; no team, no role.
    github = ini["auth.github"]
    assert github["enabled"] is True and github["allowed_organizations"] and github["role_attribute_strict"] is True
    # 3. No anonymous access and no password route in (basic auth would still take the admin password).
    assert ini["auth.anonymous"]["enabled"] is False
    assert ini["auth"]["disable_login_form"] is True
    assert ini["auth.basic"]["enabled"] is False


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
