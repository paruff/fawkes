"""The remaining platform workloads are fully Ready and the ones with an API answer it (read-only).

Second batch of #3113 (AC-BETA-01 and 05): Tekton, CloudNativePG, Weaviate, Chaos Mesh, ingress, embeddings.
Uses the same service proxy as test_platform_services.py.
"""

import json
import subprocess
from functools import cache

import pytest

pytestmark = pytest.mark.smoke

# (namespace, kind, name): all outside kube-system, none checked by name elsewhere in tests/smoke (2026-12-15 inventory).
WORKLOADS = [
    ("fawkes", "deploy", "tekton-events-controller"),
    ("fawkes", "deploy", "tekton-pipelines-webhook"),
    ("fawkes", "deploy", "tekton-triggers-webhook"),
    ("tekton-pipelines-resolvers", "deploy", "tekton-pipelines-remote-resolvers"),
    ("cloudnativepg-system", "deploy", "cloudnativepg-operator-cloudnative-pg"),
    ("fawkes", "sts", "weaviate"),  # extensions/ai: checked only where it's installed
    ("fawkes", "deploy", "transformers-inference"),  # extensions/ai
    ("chaos-mesh", "deploy", "chaos-controller-manager"),  # add-on: checked only where it's installed
    ("chaos-mesh", "deploy", "chaos-dashboard"),
    ("chaos-mesh", "deploy", "chaos-dns-server"),
    ("ingress-nginx", "deploy", "ingress-nginx-defaultbackend"),
]


@cache
def kubectl_json(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=60))


@cache
def proxy_get(namespace: str, service: str, path: str) -> str:
    """GET through the API server's service proxy; fails on any non-2xx answer."""
    return subprocess.check_output(
        ["kubectl", "get", "--raw", f"/api/v1/namespaces/{namespace}/services/{service}/proxy{path}"],
        timeout=60,
        text=True,
    )


# Add-ons are installed by hand: the AI extension (extensions/README.md) and Chaos Mesh (docs/runbooks/chaos-testing.md).
# Workload name -> the Argo CD application that installs it.
ADD_ONS = {
    "weaviate": "weaviate",
    "transformers-inference": "weaviate",
    "chaos-controller-manager": "chaos-mesh",
    "chaos-dashboard": "chaos-mesh",
    "chaos-dns-server": "chaos-mesh",
}


@cache
def require_add_on(application: str) -> None:
    found = subprocess.run(
        ["kubectl", "-n", "argocd", "get", "applications.argoproj.io", application, "--ignore-not-found", "-o", "name"],
        check=True,  # an unreachable cluster must fail, not skip
        capture_output=True,
        text=True,
        timeout=60,
    )
    if not found.stdout.strip():
        pytest.skip(f"the add-on (Argo CD application {application}) isn't installed on this cluster")


@pytest.mark.parametrize(("namespace", "kind", "name"), WORKLOADS, ids=[w[2] for w in WORKLOADS])
def test_workload_is_fully_ready(namespace: str, kind: str, name: str) -> None:
    if name in ADD_ONS:
        require_add_on(ADD_ONS[name])
    status = kubectl_json("-n", namespace, "get", kind, name)["status"]
    assert status.get("readyReplicas", 0) == status["replicas"] > 0


def test_tekton_event_listener_is_ready() -> None:
    items = kubectl_json("-n", "fawkes", "get", "eventlisteners.triggers.tekton.dev")["items"]
    assert items, "no EventListener: GitHub pushes trigger nothing"
    not_ready = [
        i["metadata"]["name"]
        for i in items
        if {c["type"]: c["status"] for c in i["status"]["conditions"]}.get("Ready") != "True"
    ]
    assert not_ready == []


def test_postgres_clusters_are_healthy() -> None:
    items = kubectl_json("get", "clusters.postgresql.cnpg.io", "-A")["items"]
    assert items, "no CloudNativePG Cluster: nothing is being checked"
    phases = {f"{i['metadata']['namespace']}/{i['metadata']['name']}": i["status"]["phase"] for i in items}
    assert {n: p for n, p in phases.items() if p != "Cluster in healthy state"} == {}


def test_weaviate_reports_ready() -> None:
    require_add_on("weaviate")
    proxy_get("fawkes", "weaviate:80", "/v1/.well-known/ready")  # raises on a non-2xx answer; the body is empty


def test_chaos_dashboard_serves_its_page() -> None:
    require_add_on("chaos-mesh")
    assert "<html" in proxy_get("chaos-mesh", "chaos-dashboard:2333", "/").lower()
