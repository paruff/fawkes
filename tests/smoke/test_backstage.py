"""Backstage is running, healthy and exposed only through its intended Ingress, and the deployed Deployment is what the values describe (read-only).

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


def test_only_the_intended_ingress_exposes_backstage() -> None:
    """#3462 brought the Ingress back (owner, #2629). It is the only one, on the host and TLS secret the values set.

    cert-manager's HTTP-01 solver adds its own Ingress for the host while a challenge is open; that one is
    cert-manager's, and whether the certificate is issued is test_every_certificate_is_ready's job.
    """
    ingress = intended_values()["ingress"]
    exposed = [
        i
        for i in kubectl("get", "ingress", "-A")["items"]
        if "backstage" in json.dumps(i["spec"])
        and i["metadata"].get("labels", {}).get("acme.cert-manager.io/http01-solver") != "true"
    ]
    found = [(i["metadata"]["namespace"], i["metadata"]["name"], i["spec"]["ingressClassName"]) for i in exposed]
    assert [(ns, cls) for ns, _, cls in found] == [(NS, ingress["className"])], found
    (spec,) = [i["spec"] for i in exposed]
    assert [r["host"] for r in spec["rules"]] == [ingress["host"]]
    assert spec["tls"] == [{"hosts": [ingress["host"]], "secretName": ingress["tls"]["secretName"]}]


def test_database_connection_is_injected_into_the_pod() -> None:
    env = {e["name"] for e in deployment()["spec"]["template"]["spec"]["containers"][0].get("env", [])}
    assert {"POSTGRES_HOST", "POSTGRES_USER", "POSTGRES_PASSWORD"} <= env


def test_deployment_applies_the_replicas_resources_and_security_context_from_the_values() -> None:
    values = intended_values()
    spec = deployment()["spec"]
    container = spec["template"]["spec"]["containers"][0]
    assert spec["replicas"] == values["backstage"]["replicas"] == 2
    assert container["resources"]["limits"] and container["resources"]["requests"]
    assert spec["template"]["spec"]["securityContext"].get("runAsNonRoot") is True
