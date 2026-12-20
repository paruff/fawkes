"""Argo CD is installed, reachable and reconciling, on the cluster kubectl points at (read-only).

Replaces tests/bdd/features/argocd-deployment.feature and argocd_bootstrap.feature. Run with `make test-live`.
"""

import json
import os
import subprocess
import urllib.request
import warnings
from functools import cache
from pathlib import Path
from urllib.parse import urlparse

import pytest

pytestmark = pytest.mark.smoke

NS = "argocd"
CORE_DEPLOYMENTS = [
    "argocd-server",
    "argocd-repo-server",
    "argocd-applicationset-controller",
    "argocd-redis",
    "argocd-dex-server",  # GitHub sign-in; Ready without listening on 2026-12-15 (#3052)
]


@cache
def kubectl(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=60))


def containers(workload: dict) -> list[dict]:
    return workload["spec"]["template"]["spec"]["containers"]


def test_namespace_is_active() -> None:
    assert kubectl("get", "ns", NS)["status"]["phase"] == "Active"


@pytest.mark.parametrize("name", CORE_DEPLOYMENTS)
def test_core_deployment_is_fully_ready(name: str) -> None:
    status = kubectl("-n", NS, "get", "deploy", name)["status"]
    assert status.get("readyReplicas", 0) == status["replicas"] > 0


def test_application_controller_is_ready() -> None:
    status = kubectl("-n", NS, "get", "sts", "argocd-application-controller")["status"]
    assert status.get("readyReplicas", 0) == status["replicas"] > 0


def test_every_pod_is_running_and_ready() -> None:
    bad = [
        p["metadata"]["name"]
        for p in kubectl("-n", NS, "get", "pods")["items"]
        if p["status"]["phase"] != "Running" or not all(c["ready"] for c in p["status"]["containerStatuses"])
    ]
    assert bad == []


def external_url() -> str:
    """The URL Argo CD is configured to be reached at (argocd-cm `url`)."""
    return kubectl("-n", NS, "get", "cm", "argocd-cm")["data"]["url"].rstrip("/")


def test_ui_ingress_routes_the_configured_host_through_nginx() -> None:
    spec = kubectl("-n", NS, "get", "ingress", "argocd-server")["spec"]
    assert spec["ingressClassName"] == "nginx"
    assert spec["rules"][0]["host"] == urlparse(external_url()).hostname


def test_dex_answers_with_its_issuer_over_the_public_host() -> None:
    """Ready is not enough: sign-in needs Dex to listen and describe itself (#3052, #3113)."""
    url = f"{external_url()}/api/dex/.well-known/openid-configuration"
    with urllib.request.urlopen(url, timeout=20) as response:
        assert response.status == 200
        assert json.load(response)["issuer"] == f"{external_url()}/api/dex"


def test_server_service_is_clusterip_on_http_and_https() -> None:
    spec = kubectl("-n", NS, "get", "svc", "argocd-server")["spec"]
    assert spec["type"] == "ClusterIP"
    assert {80, 443} <= {p["port"] for p in spec["ports"]}


def test_no_admin_password_is_in_the_config() -> None:
    # Reads the ConfigMap only: the verifier account has no access to Secrets, by design (read-rbac.yaml).
    keys = kubectl("-n", NS, "get", "cm", "argocd-cm").get("data", {})
    assert [k for k in keys if "password" in k.lower()] == []


@pytest.mark.parametrize("crd", ["applications", "applicationsets", "appprojects"])
def test_crd_is_established(crd: str) -> None:
    conditions = kubectl("get", "crd", f"{crd}.argoproj.io")["status"]["conditions"]
    assert {c["type"]: c["status"] for c in conditions}["Established"] == "True"


def read_required(path: str | None) -> set[str] | None:
    """The required-app list (#3150); None means every application is required."""
    if not path:
        return None
    lines = (line.strip() for line in Path(path).read_text(encoding="utf-8").splitlines())
    return {line for line in lines if line and not line.startswith("#")}


def gate_result(apps: list[dict], required: set[str] | None) -> tuple[dict, dict]:
    """Split unhealthy applications into failures (required or no list) and warnings (optional)."""
    state = {a["metadata"]["name"]: (a["status"]["sync"]["status"], a["status"]["health"]["status"]) for a in apps}
    unhealthy = {name: s for name, s in state.items() if s != ("Synced", "Healthy")}
    if required is None:
        return unhealthy, {}
    failures = {name: s for name, s in unhealthy.items() if name in required}
    failures |= {name: ("missing", "missing") for name in required - state.keys()}
    return failures, {name: s for name, s in unhealthy.items() if name not in required}


def test_every_application_is_synced_and_healthy() -> None:
    """Every application, or with REQUIRED_APPS_FILE (the LAN gate) every required one; the rest are warned."""
    apps = kubectl("-n", NS, "get", "applications.argoproj.io")["items"]
    assert apps, "no Applications: nothing is being reconciled"
    failures, optional = gate_result(apps, read_required(os.environ.get("REQUIRED_APPS_FILE")))
    for name, (sync, health) in optional.items():
        warnings.warn(f"optional Argo CD application {name} is {sync}/{health}, not required by the gate", stacklevel=1)
    assert failures == {}


def test_most_components_declare_requests_and_limits() -> None:
    """Pinned to the cluster as it is: the ApplicationSet controller runs without any (see the xfail below)."""
    missing = []
    for kind in ("deploy", "sts"):
        for item in kubectl("-n", NS, "get", kind)["items"]:
            for c in containers(item):
                res = c.get("resources", {})
                if not (res.get("requests") and res.get("limits")):
                    missing.append(f"{item['metadata']['name']}/{c['name']}")
    assert missing == ["argocd-applicationset-controller/applicationset-controller"]


@pytest.mark.xfail(
    strict=True,
    reason="argocd-applicationset-controller has no resource requests or limits, unlike the other Argo CD components. "
    "Set them in the Argo CD chart values, then drop this marker and the exact-list assertion above.",
)
def test_every_component_declares_requests_and_limits() -> None:
    for kind in ("deploy", "sts"):
        for item in kubectl("-n", NS, "get", kind)["items"]:
            for c in containers(item):
                res = c.get("resources", {})
                assert res.get("requests") and res.get("limits"), f"{item['metadata']['name']}/{c['name']}"
