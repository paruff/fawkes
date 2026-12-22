"""Dex test login on the dev clusters (dev-only exception to ADR-043, owner's choice 2026-12-20).

Dex keeps three local users: a developer, an approver and someone in neither team. Their bcrypt
hashes reach Dex only through the argocd-dex-test-users Secret (OpenBao -> External Secrets), so no
hash or password is in git. Argo CD maps each user by email to the same roles the GitHub teams get.
"""

import re
from pathlib import Path
from urllib.parse import urlparse

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
AKS = ROOT / "infra" / "azure-argocd" / "values-aks.yaml"
LAN = ROOT / "infra" / "terraform" / "argocd" / "values-lan.yaml"
STORE = ROOT / "scripts" / "store-secrets.sh"
EXTERNAL_SECRETS = ROOT / "platform" / "apps" / "openbao-secrets" / "externalsecrets.yaml"

USERS = {
    "fawkes-test-developer@fawkes.test": "role:developer",
    "fawkes-test-approver@fawkes.test": "role:approver",
    "fawkes-test-outsider@fawkes.test": None,
}
VALUES = [AKS, LAN]


def _cm(path: Path) -> dict:
    return yaml.safe_load(path.read_text())["configs"]


def _dex(path: Path) -> dict:
    return yaml.safe_load(_cm(path)["cm"]["dex.config"])


@pytest.mark.parametrize("values", VALUES, ids=lambda p: p.parent.name)
def test_dex_keeps_the_three_test_users(values: Path) -> None:
    dex = _dex(values)
    assert dex["enablePasswordDB"] is True
    users = {u["email"]: u for u in dex["staticPasswords"]}
    assert set(users) == set(USERS)
    for email, user in users.items():
        role = email.split("@")[0].removeprefix("fawkes-test-")
        assert user["hash"] == f"$argocd-dex-test-users:{role}-hash", "the hash comes from the Secret, never from git"
        assert user["username"] == email.split("@")[0]
        assert re.fullmatch(r"[0-9a-f-]{36}", user["userID"])


@pytest.mark.parametrize("values", VALUES, ids=lambda p: p.parent.name)
def test_no_password_or_hash_is_in_git(values: Path) -> None:
    assert not re.search(r"\$2[aby]\$\d\d\$", values.read_text()), "a bcrypt hash is committed"


@pytest.mark.parametrize("values", VALUES, ids=lambda p: p.parent.name)
def test_test_users_get_the_team_roles_by_email(values: Path) -> None:
    rbac = _cm(values)["rbac"]
    assert "email" in yaml.safe_load(rbac["scopes"])
    policy = rbac["policy.csv"]
    for email, role in USERS.items():
        if role:
            assert f"g, {email}, {role}" in policy
        else:
            assert email not in policy, "the outsider must get no role"
    assert rbac["policy.default"] == ""


@pytest.mark.parametrize("values", VALUES, ids=lambda p: p.parent.name)
def test_dex_config_has_a_connectors_list(values: Path) -> None:
    """Argo CD builds Dex's config from dex.config and fails with "malformed Dex configuration found"
    (util/dex/config.go, v3.6.6) when `connectors` is not a list. argocd-server and argocd-dex-server
    both crash on it, so a list is needed even when the only login is the local users (`connectors: []`).
    """
    assert isinstance(_dex(values).get("connectors"), list), "dex.config needs a `connectors` list"


def test_aks_keeps_github_as_a_way_in() -> None:
    assert any(c["type"] == "github" for c in _dex(AKS)["connectors"])


def test_lan_turns_dex_on() -> None:
    assert yaml.safe_load(LAN.read_text())["dex"]["enabled"] is True


def test_store_secrets_generates_the_test_users() -> None:
    text = STORE.read_text()
    assert "store argocd argocd-dex-test-users dex_test_users" in text
    assert "htpasswd" in text


def test_external_secret_brings_the_hashes_to_argo_cd() -> None:
    docs = [d for d in yaml.safe_load_all(EXTERNAL_SECRETS.read_text()) if d]
    es = next(d for d in docs if d["metadata"]["name"] == "argocd-dex-test-users")
    assert es["metadata"]["namespace"] == "argocd"
    assert es["spec"]["target"]["template"]["metadata"]["labels"]["app.kubernetes.io/part-of"] == "argocd"
    assert es["spec"]["dataFrom"] == [{"extract": {"key": "argocd/argocd-dex-test-users"}}]


def test_lan_address_is_the_lan_ingress_not_loopback() -> None:
    """Dex takes its issuer from configs.cm.url, and sign-in goes through it (#3415).

    A loopback name such as argocd.127.0.0.1.nip.io sends the LAN runner and every browser to
    itself, so the release gate's Dex check is refused. The LAN ingress serves Argo CD without TLS
    (values.yaml: server.ingress.https false), so the address is http.
    """
    values = yaml.safe_load(LAN.read_text())
    url = urlparse(values["configs"]["cm"]["url"])
    assert url.scheme == "http"
    assert url.hostname and "127.0.0.1" not in url.hostname and url.hostname != "localhost"
    assert values["global"]["domain"] == url.hostname
    assert values["server"]["ingress"]["hosts"] == [url.hostname]
