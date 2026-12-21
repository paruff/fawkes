"""OpenBao roles and policies change after first start through a scoped roles-admin (#2529, ADR-037).

Self-init creates a roles-admin policy and role bound only to openbao/openbao-roles-admin.
scripts/apply-openbao-roles.py reads the same `initialize "roles"` requests from the OpenBao
Application and replays them as roles-admin, so Git stays the one source of the roles.
"""

import importlib.util
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "platform" / "apps" / "openbao" / "openbao-application.yaml"
SCRIPT = ROOT / "scripts" / "apply-openbao-roles.py"


def _load_script():
    spec = importlib.util.spec_from_file_location("apply_openbao_roles", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _requests() -> dict[str, dict]:
    return {r["path"]: r for r in _load_script().role_requests(APP)}


def test_the_script_reads_every_role_and_policy_from_self_init():
    requests = _requests()
    values = yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["values"]
    block = values[values.index('initialize "roles"') :]
    assert set(requests) == set(re.findall(r'path = "([^"]+)"', block))
    reader = requests["auth/kubernetes/role/external-secrets-staging"]["data"]
    assert reader["bound_service_account_names"] == ["external-secrets"]
    assert reader["token_policies"] == ["external-secrets-staging"]
    policy = requests["sys/policies/acl/external-secrets-staging"]["data"]["policy"]
    assert 'path "secret/data/staging/*"' in policy


def test_self_init_creates_a_roles_admin_bound_only_to_its_service_account():
    requests = _requests()
    role = requests["auth/kubernetes/role/roles-admin"]["data"]
    assert role["bound_service_account_names"] == ["openbao-roles-admin"]
    assert role["bound_service_account_namespaces"] == ["openbao"]
    assert role["token_policies"] == ["roles-admin"]
    accounts = [
        o["metadata"]["name"]
        for o in yaml.safe_load(yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["values"])["extraObjects"]
        if o["kind"] == "ServiceAccount"
    ]
    assert "openbao-roles-admin" in accounts


def test_roles_admin_may_manage_only_policies_and_roles_and_not_itself():
    policy = _requests()["sys/policies/acl/roles-admin"]["data"]["policy"]
    rules = dict(re.findall(r'path "([^"]+)" \{ capabilities = \[([^\]]*)\] \}', policy))
    assert set(rules) == {
        "sys/policies/acl/*",
        "auth/kubernetes/role/*",
        "sys/policies/acl/roles-admin",
        "auth/kubernetes/role/roles-admin",
    }
    assert rules["sys/policies/acl/roles-admin"] == '"deny"'
    assert rules["auth/kubernetes/role/roles-admin"] == '"deny"'
    assert "secret/" not in policy and "sys/mounts" not in policy and "sys/auth" not in policy


def test_the_script_replays_everything_but_roles_admin_itself():
    replayed = [path for path, _ in _load_script().replay_plan(APP)]
    assert "sys/policies/acl/roles-admin" not in replayed
    assert "auth/kubernetes/role/roles-admin" not in replayed
    assert "auth/kubernetes/role/external-secrets-prod" in replayed
    assert all(p.startswith(("sys/policies/acl/", "auth/kubernetes/role/")) for p in replayed)


def test_the_script_sends_each_request_as_json(tmp_path):
    for path, body in _load_script().replay_plan(APP):
        data = json.loads(body)
        assert isinstance(data, dict) and data, path
