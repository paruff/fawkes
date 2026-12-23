"""The OpenTelemetry collector is running, healthy, deployed as configured, and its backends exist (read-only).

Replaces the runtime scenarios of tests/bdd/features/opentelemetry-deployment.feature. The configuration itself is checked
statically in tests/unit/test_otel_collector_config.py. Run with `make test-live`.
"""

import json
import subprocess
from functools import cache
from pathlib import Path

import pytest
import scheduling
import yaml

pytestmark = pytest.mark.smoke

NS = "monitoring"
DS = "otel-collector-opentelemetry-collector-agent"
APP = Path(__file__).resolve().parents[2] / "platform/apps/opentelemetry/otel-collector-application.yaml"


@cache
def kubectl(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=60))


def repo_config() -> dict:
    app = yaml.safe_load(APP.read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])["config"]


def test_argocd_application_is_synced_and_healthy() -> None:
    status = kubectl("-n", "argocd", "get", "applications.argoproj.io", "otel-collector")["status"]
    assert (status["sync"]["status"], status["health"]["status"]) == ("Synced", "Healthy")


def test_daemonset_runs_a_ready_collector_on_every_node() -> None:
    """Every node whose taints the collector tolerates: k3s-lan's intermittent machines are kept out on purpose."""
    ds = kubectl("-n", NS, "get", "ds", DS)
    nodes = scheduling.daemonset_nodes(kubectl("get", "nodes")["items"], ds)
    assert nodes, "no node the collector may run on"
    assert ds["status"]["desiredNumberScheduled"] == ds["status"]["numberReady"] == len(nodes)


def test_service_exposes_the_otlp_and_health_ports() -> None:
    ports = {
        p["port"] for p in kubectl("-n", NS, "get", "svc", "otel-collector-opentelemetry-collector")["spec"]["ports"]
    }
    assert {4317, 4318, 13133, 55679} <= ports


def test_health_endpoint_reports_the_server_available() -> None:
    path = f"/api/v1/namespaces/{NS}/services/otel-collector-opentelemetry-collector:13133/proxy/"
    assert (
        json.loads(subprocess.check_output(["kubectl", "get", "--raw", path], timeout=60))["status"]
        == "Server available"
    )


def test_deployed_pipelines_and_exporters_match_the_repository() -> None:
    """Catches drift: a change made in the cluster, or a sync that never landed."""
    deployed = yaml.safe_load(kubectl("-n", NS, "get", "cm", DS)["data"]["relay"])
    assert deployed["service"]["pipelines"] == repo_config()["service"]["pipelines"]
    for name, exporter in repo_config()["exporters"].items():
        if name == "debug":
            continue
        want = {k: v for k, v in exporter.items() if k in ("endpoint", "logs_endpoint")}
        assert {k: deployed["exporters"][name][k] for k in want} == want


@pytest.mark.parametrize(
    ("namespace", "service"), [("logging", "loki"), ("monitoring", "tempo"), ("monitoring", "prometheus-prometheus")]
)
def test_each_exporter_backend_service_exists(namespace: str, service: str) -> None:
    assert kubectl("-n", namespace, "get", "svc", service)["metadata"]["name"] == service


def test_prometheus_accepts_remote_write() -> None:
    """Without this the collector's metrics exporter is refused."""
    flags = subprocess.check_output(
        [
            "kubectl",
            "get",
            "--raw",
            f"/api/v1/namespaces/{NS}/services/prometheus-prometheus:9090/proxy/api/v1/status/flags",
        ],
        timeout=60,
    )
    assert json.loads(flags)["data"]["web.enable-remote-write-receiver"] == "true"
