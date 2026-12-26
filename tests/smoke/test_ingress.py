"""ingress-nginx and cert-manager serve traffic highly available, on the cluster kubectl points at (read-only).

Replaces the live scenarios of tests/bdd/features/azure_ingress_loadbalancer.feature. Run with `make test-live`.
"""

import json
import subprocess
from functools import cache

import pytest

pytestmark = pytest.mark.smoke

NS = "ingress-nginx"


@cache
def kubectl(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=60))


def controller() -> dict:
    return kubectl("-n", NS, "get", "deploy", "ingress-nginx-controller")


def service() -> dict:
    return kubectl("-n", NS, "get", "svc", "ingress-nginx-controller")


def config() -> dict:
    return kubectl("-n", NS, "get", "cm", "ingress-nginx-controller").get("data", {})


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


def test_controller_redirects_to_https_and_sends_hsts() -> None:
    expected = {
        "ssl-redirect": "true",
        "force-ssl-redirect": "false",
        "hsts": "true",
        "hsts-max-age": "86400",
        "hsts-include-subdomains": "false",
    }
    assert {key: config().get(key) for key in expected} == expected


def test_controller_is_scraped_by_prometheus() -> None:
    assert kubectl("-n", NS, "get", "servicemonitor", "ingress-nginx-controller")
