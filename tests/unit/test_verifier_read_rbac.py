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

# What the AKS smoke report files read (#3485, owner-approved 2026-12-22).
SMOKE_REPORT = [
    ("", "nodes"), ("apps", "daemonsets"), ("policy", "poddisruptionbudgets"),
    ("autoscaling", "horizontalpodautoscalers"), ("cert-manager.io", "clusterissuers"),
    ("monitoring.coreos.com", "servicemonitors"), ("monitoring.coreos.com", "prometheusrules"),
    ("tekton.dev", "pipelines"), ("storage.k8s.io", "storageclasses"),
    ("snapshot.storage.k8s.io", "volumesnapshotclasses"),
]  # fmt: skip

# Namespaces whose ConfigMaps the checks read: argocd-cm, the ingress-nginx controller config, the collector's relay
# config and Grafana's datasources. Nowhere else.
CONFIGMAP_NAMESPACES = {"argocd", "ingress-nginx", "monitoring"}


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


def test_the_smoke_report_reads_are_granted() -> None:
    assert set(SMOKE_REPORT) <= granted(cluster_role())


def test_the_cluster_role_grants_nothing_beyond_those() -> None:
    assert granted(cluster_role()) == set(LIVE) | set(ADDED) | set(ADMISSION) | set(SMOKE_REPORT)


def test_no_secret_is_readable_by_this_manifest() -> None:
    for doc in DOCS:
        for rule in doc.get("rules", []):
            assert "secrets" not in rule["resources"], rule


def roles() -> list[dict]:
    return [d for d in DOCS if d["kind"] == "Role"]


def test_configmaps_are_readable_only_in_the_namespaces_the_checks_read() -> None:
    assert ("", "configmaps") not in granted(cluster_role())
    readable = {
        r["metadata"]["namespace"] for r in roles() if any("configmaps" in rule["resources"] for rule in r["rules"])
    }
    assert readable == CONFIGMAP_NAMESPACES
    for r in roles():
        if r["metadata"]["namespace"] in CONFIGMAP_NAMESPACES:
            assert {"apiGroups": [""], "resources": ["configmaps"], "verbs": ["get", "list"]} in r["rules"]


def test_pod_logs_are_readable_only_in_fawkes() -> None:
    """test_tekton.py reads the interceptor's logs to see the forged push rejected."""
    assert ("", "pods/log") not in granted(cluster_role())
    readable = {
        r["metadata"]["namespace"] for r in roles() if any("pods/log" in rule["resources"] for rule in r["rules"])
    }
    assert readable == {"fawkes"}
    (role,) = [r for r in roles() if r["metadata"]["namespace"] == "fawkes"]
    assert role["rules"] == [{"apiGroups": [""], "resources": ["pods/log"], "verbs": ["get"]}]


def test_no_role_grants_more_than_configmaps_or_pod_logs() -> None:
    for r in roles():
        for rule in r["rules"]:
            assert rule["apiGroups"] == [""]
            assert set(rule["resources"]) <= {"configmaps", "pods/log"}, rule


def test_every_binding_is_to_the_verifier_only() -> None:
    bindings = [d for d in DOCS if d["kind"] in ("ClusterRoleBinding", "RoleBinding")]
    assert {b["kind"] for b in bindings} == {"ClusterRoleBinding", "RoleBinding"}
    for b in bindings:
        assert b["subjects"] == [SUBJECT]


def test_every_role_has_a_binding_in_its_namespace() -> None:
    bound = {(b["metadata"]["namespace"], b["roleRef"]["name"]) for b in DOCS if b["kind"] == "RoleBinding"}
    assert {(r["metadata"]["namespace"], r["metadata"]["name"]) for r in roles()} == bound
