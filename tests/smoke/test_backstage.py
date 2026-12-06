"""Backstage is running, healthy and unexposed, and the deployed Deployment is what the values describe (read-only).

Replaces the runtime scenarios of tests/bdd/features/backstage-deployment.feature and backstage-techdocs.feature. The
configuration is checked statically in tests/unit/test_backstage_values.py. Run with `make test-live`.
Login, SSO and catalog queries need a signed-in session and are not ported.
"""

import json
import subprocess
from functools import cache
from pathlib import Path

import pytest
import yaml

pytestmark = pytest.mark.smoke

NS = "fawkes"
PROXY = f"/api/v1/namespaces/{NS}/services/backstage:7007/proxy"
APP = Path(__file__).resolve().parents[2] / "platform/apps/backstage/backstage-application.yaml"


@cache
def kubectl(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=60))


def intended_values() -> dict:
    return yaml.safe_load(yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["values"])


def deployment() -> dict:
    return kubectl("-n", NS, "get", "deploy", "backstage")


def test_argocd_application_is_synced_and_healthy() -> None:
    status = kubectl("-n", "argocd", "get", "applications.argoproj.io", "backstage")["status"]
    assert (status["sync"]["status"], status["health"]["status"]) == ("Synced", "Healthy")


def test_every_replica_is_ready() -> None:
    status = deployment()["status"]
    assert status.get("readyReplicas", 0) == status["replicas"] > 0


@pytest.mark.parametrize("probe", ["liveness", "readiness"])
def test_health_endpoints_report_ok(probe: str) -> None:
    out = subprocess.check_output(["kubectl", "get", "--raw", f"{PROXY}/.backstage/health/v1/{probe}"], timeout=60)
    assert json.loads(out)["status"] == "ok"


def test_probes_target_the_health_endpoints_backstage_serves() -> None:
    container = deployment()["spec"]["template"]["spec"]["containers"][0]
    assert container["livenessProbe"]["httpGet"]["path"] == "/.backstage/health/v1/liveness"
    assert container["readinessProbe"]["httpGet"]["path"] == "/.backstage/health/v1/readiness"


def test_no_ingress_exposes_backstage() -> None:
    exposed = [
        i["metadata"]["name"] for i in kubectl("get", "ingress", "-A")["items"] if "backstage" in json.dumps(i["spec"])
    ]
    assert exposed == []


def test_database_connection_is_injected_into_the_pod() -> None:
    env = {e["name"] for e in deployment()["spec"]["template"]["spec"]["containers"][0].get("env", [])}
    assert {"POSTGRES_HOST", "POSTGRES_USER", "POSTGRES_PASSWORD"} <= env


@pytest.mark.xfail(
    strict=True,
    reason="The deployed Backstage ignores the HA, resource and security values (they sit at the top level of the Argo CD "
    "Application's values, where the chart does not read them): one replica, no requests or limits, no securityContext. "
    "Fix the nesting (see tests/unit/test_backstage_values.py), then drop this marker.",
)
def test_deployment_applies_the_replicas_resources_and_security_context_from_the_values() -> None:
    values = intended_values()
    spec = deployment()["spec"]
    container = spec["template"]["spec"]["containers"][0]
    assert spec["replicas"] == values["replicaCount"] == 2
    assert container["resources"]["limits"] and container["resources"]["requests"]
    assert spec["template"]["spec"]["securityContext"].get("runAsNonRoot") is True
