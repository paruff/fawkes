"""Grafana signs people in through Argo CD's Dex, which signs them in with GitHub (#3418, ADR-043).

Owner's option 1 on #3418 question 2 (2026-12-23): one identity provider for Argo CD, Grafana and Backstage, so the
member journey's Dex test users can sign in to Grafana too. Only uFawkes team members get a role: approvers edit,
developers view, everyone else is refused. The test users get the same roles by email, as in Argo CD.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APPLICATION = ROOT / "platform/apps/prometheus/prometheus-application.yaml"
EXTERNAL_SECRETS = ROOT / "platform/apps/openbao-secrets/externalsecrets.yaml"
DEX = "https://argocd.platform.ufawkes.dev/api/dex"


def grafana() -> dict:
    helm = yaml.safe_load(APPLICATION.read_text())["spec"]["source"]["helm"]
    return yaml.safe_load(helm["values"])["grafana"]


def oauth() -> dict:
    return grafana()["grafana.ini"]["auth.generic_oauth"]


def test_sign_in_goes_through_dex_and_github_alone_is_gone() -> None:
    ini = grafana()["grafana.ini"]
    cfg = oauth()
    assert cfg["enabled"] is True
    assert cfg["client_id"] == "grafana"
    assert (cfg["auth_url"], cfg["token_url"], cfg["api_url"]) == (f"{DEX}/auth", f"{DEX}/token", f"{DEX}/userinfo")
    assert "groups" in cfg["scopes"].split() and "email" in cfg["scopes"].split()
    assert "auth.github" not in ini or ini["auth.github"].get("enabled") is False


def test_team_or_test_user_sets_the_role_and_no_team_means_no_access() -> None:
    cfg = oauth()
    assert cfg["role_attribute_strict"] is True
    path = cfg["role_attribute_path"]
    assert "'uFawkes:approvers') && 'Editor'" in path
    assert "'uFawkes:developers') && 'Viewer'" in path
    assert "fawkes-test-approver@fawkes.test' && 'Editor'" in path
    assert "fawkes-test-developer@fawkes.test' && 'Viewer'" in path
    assert "outsider" not in path
    assert "Admin" not in path, "the built-in admin account stays the break-glass route"


def test_a_user_with_no_groups_does_not_break_the_role_rule() -> None:
    """Dex sends no groups for its local test users, and JMESPath's contains() fails on null, which ends the whole
    rule before the email checks. Grafana then refused every test user (2026-12-23).
    """
    path = oauth()["role_attribute_path"]
    assert path.count("contains(") == 2
    assert path.count("contains(groups[*] || '', ") == 2


def test_accounts_are_not_linked_by_email() -> None:
    """On only for the move from GitHub to Dex (#3418): with it, a matching email address takes over an account."""
    assert not grafana()["grafana.ini"]["auth"].get("oauth_allow_insecure_email_lookup")


def test_client_secret_comes_from_the_openbao_key_dex_reads() -> None:
    ref = grafana()["envValueFrom"]["GF_AUTH_GENERIC_OAUTH_CLIENT_SECRET"]["secretKeyRef"]
    assert (ref["name"], ref["key"]) == ("grafana-dex-oauth", "clientSecret")
    docs = [d for d in yaml.safe_load_all(EXTERNAL_SECRETS.read_text()) if d]
    secret = next(d for d in docs if d["metadata"]["name"] == "grafana-dex-oauth")
    assert secret["metadata"]["namespace"] == "monitoring"
    assert secret["spec"]["data"] == [
        {"secretKey": "clientSecret", "remoteRef": {"key": "argocd/argocd-grafana-dex", "property": "clientSecret"}}
    ]
    assert not any("secret" in k for k in oauth()), "secrets never go in the values"


def test_root_url_is_https_so_the_oauth_callback_matches() -> None:
    assert grafana()["grafana.ini"]["server"]["root_url"] == "https://grafana.platform.ufawkes.dev"


def test_grafana_is_served_over_https_at_its_root_url() -> None:
    """HTTPS plus sign-in, else closed (#2437): the ingress host is root_url's host, with a certificate."""
    values = grafana()
    ingress = values["ingress"]
    host = values["grafana.ini"]["server"]["root_url"].removeprefix("https://")
    assert ingress["enabled"] is True
    assert ingress["ingressClassName"] == "nginx"
    assert ingress["hosts"] == [host]
    assert ingress["annotations"]["cert-manager.io/cluster-issuer"] == "letsencrypt-prod"
    assert ingress["annotations"]["nginx.ingress.kubernetes.io/ssl-redirect"] == "true"
    assert ingress["tls"] == [{"secretName": "grafana-tls", "hosts": [host]}]
