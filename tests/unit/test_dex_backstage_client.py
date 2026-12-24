"""Backstage signs in through Argo CD's Dex on AKS (#3463, ADR-047).

Dex gets a `backstage` static client whose secret reaches Dex only through the argocd-backstage-dex Secret
(OpenBao -> External Secrets), so no secret is in git. Argo CD has no other way in than this Dex, so the
GitHub connector must stay exactly as it was.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
AKS = ROOT / "infra" / "azure-argocd" / "values-aks.yaml"


def _dex() -> dict:
    return yaml.safe_load(yaml.safe_load(AKS.read_text())["configs"]["cm"]["dex.config"])


def test_dex_has_a_backstage_client_with_its_redirect() -> None:
    clients = [c for c in _dex()["staticClients"] if c["id"] == "backstage"]
    assert clients == [
        {
            "id": "backstage",
            "name": "Backstage",
            "secret": "$argocd-backstage-dex:clientSecret",
            "redirectURIs": ["https://backstage.platform.ufawkes.dev/api/auth/oidc/handler/frame"],
        }
    ]


def test_dex_has_no_other_clients_than_grafana_and_backstage() -> None:
    assert sorted(c["id"] for c in _dex()["staticClients"]) == ["backstage", "grafana"]


def test_the_github_connector_is_unchanged() -> None:
    assert _dex()["connectors"] == [
        {
            "type": "github",
            "id": "github",
            "name": "GitHub",
            "config": {
                "clientID": "$argocd-github-oauth:clientID",
                "clientSecret": "$argocd-github-oauth:clientSecret",
                "orgs": [{"name": "uFawkes", "teams": ["developers", "approvers"]}],
                "teamNameField": "slug",
            },
        }
    ]
