"""The verifier may port-forward in three namespaces and do nothing more (#2352)."""

from pathlib import Path

import yaml

MANIFEST = Path(__file__).resolve().parents[2] / "docs/runbooks/golden-path-verifier/portforward-rbac.yaml"
DOCS = [d for d in yaml.safe_load_all(MANIFEST.read_text()) if d]
SUBJECT = {"kind": "ServiceAccount", "name": "golden-path-verifier", "namespace": "fawkes"}


def test_only_roles_in_monitoring_and_fawkes_grant_portforward_create() -> None:
    roles = [d for d in DOCS if d["kind"] == "Role" and d["metadata"]["name"] == "golden-path-verifier-portforward"]
    assert {r["metadata"]["namespace"] for r in roles} == {"monitoring", "logging", "fawkes"}
    for role in roles:
        assert role["rules"] == [{"apiGroups": [""], "resources": ["pods/portforward"], "verbs": ["create"]}]


def test_every_binding_is_to_the_verifier_and_its_own_namespace_role() -> None:
    bindings = [d for d in DOCS if d["kind"] == "RoleBinding"]
    assert len(bindings) == 4
    for b in bindings:
        assert b["subjects"] == [SUBJECT]
        assert b["roleRef"]["kind"] == "Role"
    assert not [d for d in DOCS if d["kind"] in ("ClusterRole", "ClusterRoleBinding")]


def test_the_verifier_may_read_exactly_one_secret_the_backstage_plane_token() -> None:
    # The devex plane sends it as a Bearer token; without this it sends an empty one and gets 401.
    (role,) = [d for d in DOCS if d["kind"] == "Role" and d["metadata"]["name"] == "golden-path-verifier-plane-token"]
    assert role["metadata"]["namespace"] == "fawkes"
    assert role["rules"] == [
        {"apiGroups": [""], "resources": ["secrets"], "resourceNames": ["backstage-plane-token"], "verbs": ["get"]}
    ]
