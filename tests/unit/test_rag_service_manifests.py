"""The RAG service's Kubernetes manifests agree with each other and with the service code.

Replaces the static scenarios of tests/bdd/features/rag-service.feature (deployment, service, ingress, config,
resources, security context). The live scenarios (health over HTTP, query latency under 500 ms, result relevance)
need a cluster with an indexed Weaviate and belong to `make test-live`; the query logic itself is covered by
extensions/ai/services/rag/tests.
"""

from functools import cache
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DIR = REPO_ROOT / "extensions/ai/rag-service"
SERVICE_MAIN = (REPO_ROOT / "extensions/ai/services/rag/app/main.py").read_text()


@cache
def manifest(name: str) -> dict:
    return next(d for d in yaml.safe_load_all((DIR / f"{name}.yaml").read_text()) if d)


def pod_spec() -> dict:
    return manifest("deployment")["spec"]["template"]["spec"]


def container() -> dict:
    return pod_spec()["containers"][0]


def test_two_replicas_for_availability() -> None:
    assert manifest("deployment")["spec"]["replicas"] == 2


def test_service_is_clusterip_on_port_80_and_selects_the_pods() -> None:
    svc = manifest("service")["spec"]
    assert svc["type"] == "ClusterIP"
    assert [p["port"] for p in svc["ports"]] == [80]
    pod_labels = manifest("deployment")["spec"]["template"]["metadata"]["labels"]
    assert svc["selector"].items() <= pod_labels.items()


def test_service_target_port_is_a_named_container_port() -> None:
    target = manifest("service")["spec"]["ports"][0]["targetPort"]
    assert target in {p["name"] for p in container()["ports"]}


def test_ingress_routes_the_host_to_the_service() -> None:
    spec = manifest("ingress")["spec"]
    assert spec["ingressClassName"] == "nginx"
    rule = spec["rules"][0]
    assert rule["host"] == "rag-service.127.0.0.1.nip.io"
    backend = rule["http"]["paths"][0]["backend"]["service"]
    assert backend["name"] == manifest("service")["metadata"]["name"]
    assert backend["port"]["number"] in {p["port"] for p in manifest("service")["spec"]["ports"]}


def test_every_configmap_key_the_deployment_reads_exists() -> None:
    config = manifest("configmap")
    refs = [
        e["valueFrom"]["configMapKeyRef"] for e in container()["env"] if "configMapKeyRef" in e.get("valueFrom", {})
    ]
    assert refs
    for ref in refs:
        assert ref["name"] == config["metadata"]["name"] == "rag-service-config"
        assert ref["key"] in config["data"], f"{ref['key']} missing from the ConfigMap"


def test_weaviate_url_points_at_the_weaviate_service() -> None:
    assert "weaviate" in manifest("configmap")["data"]["weaviate_url"]


def test_environment_variables_are_the_ones_the_service_reads() -> None:
    for env in container()["env"]:
        assert f'os.getenv("{env["name"]}"' in SERVICE_MAIN, f"service never reads {env['name']}"


def test_resource_requests_and_limits() -> None:
    res = container()["resources"]
    assert (str(res["requests"]["cpu"]), res["requests"]["memory"]) == ("500m", "1Gi")
    assert (str(res["limits"]["cpu"]), res["limits"]["memory"]) == ("1", "1Gi")


def test_pod_runs_non_root_with_a_locked_down_container() -> None:
    assert pod_spec()["securityContext"]["runAsNonRoot"] is True
    sc = container()["securityContext"]
    assert sc["allowPrivilegeEscalation"] is False
    assert sc["readOnlyRootFilesystem"] is True
    assert sc["capabilities"]["drop"] == ["ALL"]
    assert sc["seccompProfile"]["type"] == "RuntimeDefault"


@pytest.mark.parametrize(("probe", "path"), [("livenessProbe", "/api/v1/health"), ("readinessProbe", "/ready")])
def test_probes_hit_endpoints_the_service_serves(probe: str, path: str) -> None:
    get = container()[probe]["httpGet"]
    assert get["path"] == path
    assert f'"{path}"' in SERVICE_MAIN


def test_image_is_pinned_and_labels_follow_the_platform_standard() -> None:
    assert not container()["image"].endswith(":latest") and ":" in container()["image"]
    labels = manifest("deployment")["metadata"]["labels"]
    assert {
        "app",
        "app.kubernetes.io/version",
        "app.kubernetes.io/component",
        "app.kubernetes.io/managed-by",
    } <= labels.keys()


def test_metrics_are_scraped_from_the_port_and_path_the_service_exposes() -> None:
    annotations = manifest("deployment")["spec"]["template"]["metadata"]["annotations"]
    assert annotations["prometheus.io/path"] == "/metrics"
    assert annotations["prometheus.io/port"] == str(container()["ports"][0]["containerPort"])
    assert 'app.mount("/metrics"' in SERVICE_MAIN
