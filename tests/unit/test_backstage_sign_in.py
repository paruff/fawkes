"""Backstage runs our signed image, signs in through Argo CD's Dex (#3463), and admits only catalog/org.yaml users."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "platform/apps/backstage/backstage-application.yaml"
DEX = ROOT / "infra/azure-argocd/values-aks.yaml"
ORG = ROOT / "catalog/org.yaml"
ORG_URL = "https://github.com/uFawkes/fawkes/blob/main/catalog/org.yaml"


def backstage_values() -> dict:
    return yaml.safe_load(yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["values"])["backstage"]


def app_config() -> dict:
    return backstage_values()["appConfig"]


def env() -> dict[str, dict]:
    return {e["name"]: e for e in backstage_values()["extraEnvVars"]}


def test_the_image_is_ours_pinned_by_digest_and_pulled_with_the_read_only_secret() -> None:
    image = backstage_values()["image"]
    assert f"{image['registry']}/{image['repository']}" == "ghcr.io/paruff/fawkes-backstage"
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", image["digest"])
    # The package is private. Never ghcr-push-creds: that token can write packages.
    assert image["pullSecrets"] == ["ghcr-pull"]


def test_sign_in_goes_through_argo_cds_dex_and_nothing_else() -> None:
    """Backstage's own GitHub sign-in stays off until it checks teams: it would admit an outsider (ADR-047, task 3b)."""
    cm = yaml.safe_load(DEX.read_text())["configs"]["cm"]
    auth = app_config()["auth"]
    assert set(auth["providers"]) == {"oidc"}
    oidc = auth["providers"]["oidc"]["production"]
    assert auth["environment"] == "production"
    assert oidc["metadataUrl"] == f"{cm['url']}/api/dex/.well-known/openid-configuration"
    assert oidc["clientId"] in {client["id"] for client in yaml.safe_load(cm["dex.config"])["staticClients"]}
    assert oidc["clientSecret"] == "${AUTH_DEX_CLIENT_SECRET}"
    assert oidc["signIn"]["resolvers"] == [{"resolver": "preferredUsernameMatchingUserEntityName"}]


def test_sign_in_never_asks_dex_for_a_refresh_token() -> None:
    """One refresh request stops Dex 2.46.0 for every client, Argo CD included (dexidp/dex#5017)."""
    assert "offline_access" not in str(app_config()["auth"])


def test_sign_in_secrets_are_required_and_come_from_openbao() -> None:
    """Without one the pod must not start: the rollout then stops and the old pods keep serving."""
    for name, secret, key in (
        ("AUTH_DEX_CLIENT_SECRET", "backstage-dex-oauth", "clientSecret"),
        ("AUTH_SESSION_SECRET", "backstage-session", "AUTH_SESSION_SECRET"),
    ):
        assert env()[name]["valueFrom"]["secretKeyRef"] == {"name": secret, "key": key}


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
    """Dex redirects to backend.baseUrl, which must match its client's redirect URI (#3463)."""
    config = app_config()
    host = "https://backstage.platform.ufawkes.dev"
    assert config["app"]["baseUrl"] == config["backend"]["baseUrl"] == host
