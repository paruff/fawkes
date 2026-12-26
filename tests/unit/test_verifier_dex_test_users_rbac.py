"""The nightly member journeys read the Dex test users' passwords, and nothing else (#3416, #3737).

The owner decided on 2026-12-25 that the verifier account may `get` the one Secret argocd/argocd-dex-test-users.
"""

from pathlib import Path

import yaml

MANIFEST = Path(__file__).resolve().parents[2] / "docs/runbooks/golden-path-verifier/dex-test-users-rbac.yaml"
SUBJECT = {"kind": "ServiceAccount", "name": "golden-path-verifier", "namespace": "fawkes"}


def docs() -> list[dict]:
    return [d for d in yaml.safe_load_all(MANIFEST.read_text()) if d]


def test_one_role_in_argocd_may_get_only_the_dex_test_users_secret() -> None:
    (role,) = [d for d in docs() if d["kind"] == "Role"]
    assert role["metadata"]["namespace"] == "argocd"
    assert role["rules"] == [
        {"apiGroups": [""], "resources": ["secrets"], "resourceNames": ["argocd-dex-test-users"], "verbs": ["get"]}
    ]


def test_the_role_is_bound_to_the_verifier_alone() -> None:
    (role,) = [d for d in docs() if d["kind"] == "Role"]
    (binding,) = [d for d in docs() if d["kind"] == "RoleBinding"]
    assert binding["metadata"]["namespace"] == "argocd"
    assert binding["roleRef"] == {
        "apiGroup": "rbac.authorization.k8s.io",
        "kind": "Role",
        "name": role["metadata"]["name"],
    }
    assert binding["subjects"] == [SUBJECT]


def test_nothing_cluster_wide() -> None:
    assert {d["kind"] for d in docs()} == {"Role", "RoleBinding"}
