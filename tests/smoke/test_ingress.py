"""ingress-nginx and cert-manager serve traffic highly available, on the cluster kubectl points at (read-only).

Replaces the live scenarios of tests/bdd/features/azure_ingress_loadbalancer.feature. Run with `make test-live`.
"""

import json
import subprocess
from functools import cache

import pytest

pytestmark = pytest.mark.smoke

NS = "ingress-nginx"
AKS_PROFILE_GAP = (
    "The ingress-nginx Application sets inline local-development values and never uses values-azure.yaml, so on AKS "
    "the public load balancer has no HTTPS redirect, HSTS, Azure health-probe path, ServiceMonitor or HPA (#2854)."
)


@cache
def kubectl(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=60))


def controller() -> dict:
    return kubectl("-n", NS, "get", "deploy", "ingress-nginx-controller")


def service() -> dict:
    return kubectl("-n", NS, "get", "svc", "ingress-nginx-controller")


def config() -> dict:
    return kubectl("-n", NS, "get", "cm", "ingress-nginx-controller").get("data", {})


def on_aks() -> bool:
    nodes = kubectl("get", "nodes")["items"]
    return all(n["spec"].get("providerID", "").startswith("azure://") for n in nodes)


def test_argocd_application_is_synced_and_healthy() -> None:
    status = kubectl("-n", "argocd", "get", "applications.argoproj.io", "ingress-nginx")["status"]
    assert (status["sync"]["status"], status["health"]["status"]) == ("Synced", "Healthy")


def test_controller_runs_two_ready_replicas_spread_across_nodes() -> None:
    assert controller()["status"].get("readyReplicas", 0) >= 2
    assert controller()["spec"]["template"]["spec"]["affinity"]["podAntiAffinity"]


def test_a_disruption_budget_keeps_one_controller_up() -> None:
    assert kubectl("-n", NS, "get", "pdb", "ingress-nginx-controller")["spec"]["minAvailable"] == 1


def test_load_balancer_has_an_address_and_keeps_client_ips() -> None:
    assert service()["spec"]["type"] == "LoadBalancer"
    assert service()["status"]["loadBalancer"]["ingress"]
    assert service()["spec"]["externalTrafficPolicy"] == "Local"


def test_server_tokens_are_hidden_and_metrics_are_served() -> None:
    assert config()["hide-server-tokens"] == "true"
    ports = {p["port"] for p in kubectl("-n", NS, "get", "svc", "ingress-nginx-controller-metrics")["spec"]["ports"]}
    assert 10254 in ports


@pytest.mark.parametrize("issuer", ["letsencrypt-staging", "letsencrypt-prod"])
def test_lets_encrypt_cluster_issuers_are_ready(issuer: str) -> None:
    conditions = kubectl("get", "clusterissuer", issuer)["status"]["conditions"]
    assert {"type": "Ready", "status": "True"}.items() <= next(c for c in conditions if c["type"] == "Ready").items()


@pytest.mark.xfail(strict=True, reason=AKS_PROFILE_GAP)
def test_aks_load_balancer_redirects_to_https_with_hsts_and_a_health_probe() -> None:
    if not on_aks():
        pytest.xfail("not AKS: the local-development profile is correct here")
    assert (config().get("ssl-redirect"), config().get("hsts")) == ("true", "true")
    annotations = service()["metadata"].get("annotations", {})
    assert annotations["service.beta.kubernetes.io/azure-load-balancer-health-probe-request-path"] == "/healthz"


@pytest.mark.xfail(strict=True, reason=AKS_PROFILE_GAP)
def test_aks_controller_is_scraped_and_autoscaled() -> None:
    if not on_aks():
        pytest.xfail("not AKS")
    assert kubectl("-n", NS, "get", "servicemonitor")["items"]
    assert kubectl("-n", NS, "get", "hpa")["items"]
