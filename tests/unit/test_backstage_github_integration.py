"""Backstage can create repos: it has a GitHub integration and the token behind it (#2354).

The third scaffold run on AKS failed at publish:github with "No token available for host: github.com":
the chart reads only backstage.extraEnvVars (a top-level extraEnvVars is ignored), the running config had no
integrations block, and no Secret existed. The token itself is supplied by hand and lives in OpenBao.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SECRET = "backstage-github-credentials"


def _backstage_values() -> dict:
    app = yaml.safe_load((ROOT / "platform/apps/backstage/backstage-application.yaml").read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])["backstage"]


def test_the_github_integration_reads_its_token_from_the_environment():
    assert _backstage_values()["appConfig"]["integrations"]["github"] == [
        {"host": "github.com", "token": "${GITHUB_TOKEN}"}
    ]


def test_the_token_env_is_where_the_chart_reads_it_and_cannot_block_startup():
    env = {e["name"]: e for e in _backstage_values()["extraEnvVars"]}
    ref = env["GITHUB_TOKEN"]["valueFrom"]["secretKeyRef"]
    assert (ref["name"], ref["key"]) == (SECRET, "token")
    assert ref["optional"] is True  # a missing Secret must not take the portal down


def test_an_external_secret_materialises_it_from_openbao():
    docs = yaml.safe_load_all((ROOT / "platform/apps/openbao-secrets/externalsecrets.yaml").read_text())
    es = next(d for d in docs if d and d["metadata"]["name"] == SECRET)
    assert es["metadata"]["namespace"] == "fawkes"
    assert es["spec"]["dataFrom"] == [{"extract": {"key": f"fawkes/{SECRET}"}}]
