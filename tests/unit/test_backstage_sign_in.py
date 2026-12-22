"""Backstage turns on GitHub sign-in and admits only the people in catalog/org.yaml (#2190, owner 2026-12-21)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "platform/apps/backstage/backstage-application.yaml"
ORG = ROOT / "catalog/org.yaml"
ORG_URL = "https://github.com/uFawkes/fawkes/blob/main/catalog/org.yaml"


def app_config() -> dict:
    values = yaml.safe_load(yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["values"])
    return values["backstage"]["appConfig"]


def test_github_sign_in_is_on_with_the_oauth_app_from_the_secret() -> None:
    github = app_config()["auth"]["providers"]["github"]["production"]
    assert github["clientId"] == "${AUTH_GITHUB_CLIENT_ID}"
    assert github["clientSecret"] == "${AUTH_GITHUB_CLIENT_SECRET}"
    assert github["signIn"]["resolvers"] == [{"resolver": "usernameMatchingUserEntityName"}]


def test_only_the_org_file_may_define_users_and_groups() -> None:
    catalog = app_config()["catalog"]
    for rule in catalog["rules"]:
        assert not {"User", "Group"} & set(rule["allow"]), "a service repo could make someone a member"
    (org,) = [loc for loc in catalog["locations"] if loc["target"] == ORG_URL]
    assert org["rules"] == [{"allow": ["User", "Group"]}]


def test_every_user_belongs_only_to_groups_that_exist() -> None:
    entities = [e for e in yaml.safe_load_all(ORG.read_text()) if e]
    assert {e["kind"] for e in entities} == {"User", "Group"}
    groups = {e["metadata"]["name"] for e in entities if e["kind"] == "Group"}
    users = [e for e in entities if e["kind"] == "User"]
    assert users
    for user in users:
        assert set(user["spec"]["memberOf"]) <= groups, user["metadata"]["name"]


def test_the_sign_in_callback_address_is_the_ingress_host() -> None:
    """GitHub redirects to app.baseUrl, which must match the OAuth app's callback host (#2629)."""
    config = app_config()
    host = "https://backstage.platform.ufawkes.dev"
    assert config["app"]["baseUrl"] == config["backend"]["baseUrl"] == host
