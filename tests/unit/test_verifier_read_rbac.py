"""The verifier's read access is in Git, read-only, and covers what the checks read (#3113, #3141, owner-approved 2026-12-15).

The live ClusterRole was applied by hand and had no manifest. It could not read AppProjects or ApplicationSets (so
`Detect Bootstrap Drift` never passed) or most of what the platform smoke tests read.
"""

from pathlib import Path

import yaml

MANIFEST = Path(__file__).resolve().parents[2] / "docs/runbooks/golden-path-verifier/read-rbac.yaml"
DOCS = [d for d in yaml.safe_load_all(MANIFEST.read_text()) if d]
SUBJECT = {"kind": "ServiceAccount", "name": "golden-path-verifier", "namespace": "fawkes"}

# (apiGroup, resource) pairs the live ClusterRole already granted: they must not be lost when this is applied.
LIVE = [
    ("", "pods"), ("", "services"), ("", "persistentvolumeclaims"), ("", "events"), ("", "services/proxy"),
    ("apps", "deployments"), ("apps", "replicasets"),
    ("argoproj.io", "applications"), ("argoproj.io", "rollouts"), ("argoproj.io", "analysisruns"),
    ("argoproj.io", "analysistemplates"),
    ("tekton.dev", "pipelineruns"), ("tekton.dev", "taskruns"),
    ("postgresql.cnpg.io", "clusters"), ("metrics.k8s.io", "pods"),
]  # fmt: skip

# Added for the drift check and the platform smoke tests.
ADDED = [
    ("", "namespaces"), ("apps", "statefulsets"), ("networking.k8s.io", "ingresses"),
    ("argoproj.io", "appprojects"), ("argoproj.io", "applicationsets"),
    ("external-secrets.io", "externalsecrets"), ("external-secrets.io", "clustersecretstores"),
    ("cert-manager.io", "certificates"), ("admissionregistration.k8s.io", "validatingwebhookconfigurations"),
    ("triggers.tekton.dev", "eventlisteners"), ("apiextensions.k8s.io", "customresourcedefinitions"),
]  # fmt: skip

# What scripts/validate-golden-path-admission.sh reads (#3058, AC-BETA-06).
ADMISSION = [("kyverno.io", "clusterpolicies"), ("wgpolicyk8s.io", "policyreports")]


def cluster_role() -> dict:
    (role,) = [d for d in DOCS if d["kind"] == "ClusterRole"]
    assert role["metadata"]["name"] == "golden-path-verifier"
    return role


def granted(role: dict) -> set[tuple[str, str]]:
    return {(g, r) for rule in role["rules"] for g in rule["apiGroups"] for r in rule["resources"]}


def test_every_verb_is_read_only() -> None:
    for doc in DOCS:
        for rule in doc.get("rules", []):
            assert set(rule["verbs"]) <= {"get", "list"}, rule


def test_nothing_that_was_readable_is_lost() -> None:
    assert set(LIVE) <= granted(cluster_role())


def test_the_drift_and_smoke_reads_are_granted() -> None:
    assert set(ADDED) <= granted(cluster_role())


def test_the_admission_plane_reads_are_granted() -> None:
    assert set(ADMISSION) <= granted(cluster_role())


def test_the_cluster_role_grants_nothing_beyond_those() -> None:
    assert granted(cluster_role()) == set(LIVE) | set(ADDED) | set(ADMISSION)


def test_no_secret_is_readable_by_this_manifest() -> None:
    for doc in DOCS:
        for rule in doc.get("rules", []):
            assert "secrets" not in rule["resources"], rule


def test_configmaps_are_readable_only_in_the_argocd_namespace() -> None:
    assert ("", "configmaps") not in granted(cluster_role())
    (role,) = [d for d in DOCS if d["kind"] == "Role"]
    assert role["metadata"]["namespace"] == "argocd"
    assert role["rules"] == [{"apiGroups": [""], "resources": ["configmaps"], "verbs": ["get", "list"]}]


def test_both_bindings_are_to_the_verifier_only() -> None:
    bindings = [d for d in DOCS if d["kind"] in ("ClusterRoleBinding", "RoleBinding")]
    assert {b["kind"] for b in bindings} == {"ClusterRoleBinding", "RoleBinding"}
    for b in bindings:
        assert b["subjects"] == [SUBJECT]
