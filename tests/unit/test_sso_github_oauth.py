"""Backstage signs in with GitHub through the OAuth app stored in OpenBao (ADR-043, #2190)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BACKSTAGE = ROOT / "platform" / "apps" / "backstage" / "backstage-application.yaml"


def backstage_env() -> dict[str, dict]:
    app = yaml.safe_load(BACKSTAGE.read_text())
    values = yaml.safe_load(app["spec"]["source"]["helm"]["values"])
    containers = values["backstage"]["extraEnvVars"]
    return {e["name"]: e for e in containers}


def test_backstage_reads_its_github_oauth_app_from_the_openbao_secret() -> None:
    env = backstage_env()
    for name, key in (("AUTH_GITHUB_CLIENT_ID", "clientID"), ("AUTH_GITHUB_CLIENT_SECRET", "clientSecret")):
        ref = env[name]["valueFrom"]["secretKeyRef"]
        assert (ref["name"], ref["key"]) == ("backstage-github-oauth", key)
