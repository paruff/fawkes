"""The shared CloudNativePG cluster gives every service a database, a role and a stored login (KL-19).

Replaces tests/bdd/features/postgresql-deployment.feature; the live half is tests/smoke/test_postgres.py.
"""

import re
from functools import cache
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
CLUSTER = ROOT / "platform/apps/postgresql/db-shared-dev-cluster.yaml"


@cache
def spec() -> dict:
    return yaml.safe_load(CLUSTER.read_text())["spec"]


def created_roles() -> set[str]:
    return {m[1] for s in spec()["bootstrap"]["initdb"]["postInitSQL"] if (m := re.match(r"CREATE ROLE (\w+)", s))}


def database_owners() -> dict[str, str]:
    sql = spec()["bootstrap"]["initdb"]["postInitSQL"]
    return {m[1]: m[2] for s in sql if (m := re.match(r"CREATE DATABASE (\w+) OWNER (\w+)", s))}


def managed_roles() -> dict[str, str]:
    return {r["name"]: r["passwordSecret"]["name"] for r in spec()["managed"]["roles"]}


def stored_logins() -> dict[str, tuple[str, str]]:
    """Secret name -> (user, database) from scripts/store-secrets.sh `db_login` lines."""
    text = (ROOT / "scripts/store-secrets.sh").read_text()
    return {m[1]: (m[2], m[3]) for m in re.finditer(r"^store fawkes (\S+) db_login (\S+) (\S+)", text, re.MULTILINE)}


def test_every_created_role_owns_a_database_and_is_managed() -> None:
    assert created_roles() == set(database_owners().values()) == set(managed_roles())


@pytest.mark.parametrize("role", sorted(managed_roles()))
def test_each_role_password_comes_from_a_stored_login_for_that_role_and_database(role: str) -> None:
    secret = managed_roles()[role]
    owned = {db for db, owner in database_owners().items() if owner == role}
    assert secret in stored_logins(), f"scripts/store-secrets.sh never stores {secret}"
    user, database = stored_logins()[secret]
    assert user == role and database in owned


def test_superuser_login_is_stored() -> None:
    initdb = spec()["bootstrap"]["initdb"]
    assert stored_logins()[initdb["secret"]["name"]] == (initdb["owner"], initdb["database"])


def test_clients_authenticate_with_scram_only() -> None:
    assert spec()["postgresql"]["parameters"]["password_encryption"] == "scram-sha-256"
    methods = {rule.split()[-1] for rule in spec()["postgresql"]["pg_hba"]}
    assert methods - {"reject"} == {"scram-sha-256"}


def test_storage_is_persistent_and_uses_the_default_storage_class() -> None:
    assert spec()["storage"]["size"].endswith("Gi")
    assert "storageClass" not in spec()["storage"]  # AKS has no "standard" class (#1751)


def test_metrics_are_scraped() -> None:
    assert spec()["monitoring"]["enablePodMonitor"] is True


def test_client_connections_must_use_tls() -> None:
    """CloudNativePG appends `host all all all`, which accepts plaintext, so the last rule must reject it first."""
    *client_rules, last = (rule.split() for rule in spec()["postgresql"]["pg_hba"])
    assert client_rules and all(rule[0] == "hostssl" for rule in client_rules)
    assert last == ["hostnossl", "all", "all", "all", "reject"]
