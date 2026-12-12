"""Grafana signs people in with GitHub, only members of the uFawkes org, by team (ADR-043, #2190)."""

from pathlib import Path

import yaml

APPLICATION = Path(__file__).resolve().parents[2] / "platform/apps/prometheus/prometheus-application.yaml"


def grafana() -> dict:
    helm = yaml.safe_load(APPLICATION.read_text())["spec"]["source"]["helm"]
    return yaml.safe_load(helm["values"])["grafana"]


def github() -> dict:
    return grafana()["grafana.ini"]["auth.github"]


def test_github_sign_in_is_limited_to_the_org() -> None:
    cfg = github()
    assert cfg["enabled"] is True
    assert cfg["allowed_organizations"] == "uFawkes"
    assert "read:org" in cfg["scopes"]


def test_team_membership_sets_the_role_and_no_team_means_no_access() -> None:
    cfg = github()
    assert cfg["role_attribute_strict"] is True
    path = cfg["role_attribute_path"]
    assert "@uFawkes/approvers" in path and "@uFawkes/developers" in path
    assert "Admin" not in path, "the built-in admin account stays the break-glass route"


def test_client_id_and_secret_come_from_the_openbao_secret() -> None:
    env = grafana()["envValueFrom"]
    for var, key in (("GF_AUTH_GITHUB_CLIENT_ID", "clientID"), ("GF_AUTH_GITHUB_CLIENT_SECRET", "clientSecret")):
        ref = env[var]["secretKeyRef"]
        assert (ref["name"], ref["key"]) == ("grafana-github-oauth", key)


def test_root_url_is_https_so_the_oauth_callback_matches() -> None:
    assert grafana()["grafana.ini"]["server"]["root_url"].startswith("https://")
    assert not any("client_secret" in k for k in github()), "secrets never go in the values"
