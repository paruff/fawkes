"""The three sample apps are wired for Argo CD, routing, probes, metrics, DORA and Backstage (KL-19).

Replaces tests/bdd/features/sample-apps-deployment.feature, which had no step definitions and never ran. The apps are
in platform/apps-deferred/samples, so these check the repo.
"""

import re
from functools import cache
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
APPS = ["sample-java-app", "sample-python-app", "sample-nodejs-app"]
LANGUAGE = {"sample-java-app": "java", "sample-python-app": "python", "sample-nodejs-app": "nodejs"}
# Where each app's own code declares the routes its probes and metrics annotation use.
ROUTES = {
    "sample-python-app": "app/main.py",
    "sample-nodejs-app": "src/index.js",
}


def application(app: str) -> dict:
    return yaml.safe_load((ROOT / f"platform/apps-deferred/samples/{app}-application.yaml").read_text())


@cache
def manifests(app: str) -> dict[str, dict]:
    path = ROOT / application(app)["spec"]["source"]["path"]
    docs = [d for f in sorted(path.glob("*.yaml")) for d in yaml.safe_load_all(f.read_text()) if d]
    return {d["kind"]: d for d in docs}


def container(app: str) -> dict:
    return manifests(app)["Deployment"]["spec"]["template"]["spec"]["containers"][0]


@pytest.mark.parametrize("app", APPS)
def test_argocd_syncs_the_app_into_fawkes_samples(app: str) -> None:
    spec = application(app)["spec"]
    assert (ROOT / spec["source"]["path"]).is_dir()
    assert spec["destination"]["namespace"] == "fawkes-samples"
    assert spec["syncPolicy"]["automated"] == {"prune": True, "selfHeal": True}
    assert {m["metadata"]["namespace"] for m in manifests(app).values()} == {"fawkes-samples"}


@pytest.mark.parametrize("app", APPS)
def test_dora_collection_is_annotated(app: str) -> None:
    annotations = application(app)["metadata"]["annotations"]
    assert (annotations["dora.fawkes.io/collect-metrics"], annotations["dora.fawkes.io/environment"]) == ("true", "dev")


@pytest.mark.parametrize("app", APPS)
def test_two_replicas_behind_a_service_and_tls_ingress(app: str) -> None:
    deploy, svc, ingress = (manifests(app)[k] for k in ("Deployment", "Service", "Ingress"))
    assert deploy["spec"]["replicas"] == 2
    assert svc["spec"]["selector"].items() <= deploy["spec"]["template"]["metadata"]["labels"].items()
    port = container(app)["ports"][0]
    assert svc["spec"]["ports"][0]["targetPort"] in (port["name"], port["containerPort"])
    host = f"{app}.fawkes.idp"
    assert ingress["spec"]["tls"][0]["hosts"] == [host] and ingress["spec"]["rules"][0]["host"] == host
    backend = ingress["spec"]["rules"][0]["http"]["paths"][0]["backend"]["service"]
    assert backend == {"name": svc["metadata"]["name"], "port": {"number": svc["spec"]["ports"][0]["port"]}}


@pytest.mark.parametrize("app", APPS)
def test_hardened_with_requests_and_limits(app: str) -> None:
    c = container(app)
    ctx = c["securityContext"]
    assert ctx["runAsNonRoot"] and ctx["readOnlyRootFilesystem"] and ctx["capabilities"]["drop"] == ["ALL"]
    assert all({"cpu", "memory"} <= c["resources"][k].keys() for k in ("requests", "limits"))


@pytest.mark.parametrize("app", sorted(ROUTES))
def test_probe_and_metrics_paths_are_served_by_the_app(app: str) -> None:
    code = (ROOT / "services/samples" / app / ROUTES[app]).read_text()
    pod = manifests(app)["Deployment"]["spec"]["template"]
    paths = {container(app)[p]["httpGet"]["path"] for p in ("livenessProbe", "readinessProbe")}
    paths.add(pod["metadata"]["annotations"]["prometheus.io/path"])
    for path in paths:
        assert re.search(rf"[\"']{re.escape(path)}[\"']", code), f"{app} does not serve {path}"


def test_java_app_exposes_health_and_prometheus() -> None:
    props = (ROOT / "services/samples/sample-java-app/src/main/resources/application.properties").read_text()
    assert {"health", "prometheus"} <= set(re.findall(r"exposure\.include=(.*)", props)[0].split(","))
    annotations = manifests("sample-java-app")["Deployment"]["spec"]["template"]["metadata"]["annotations"]
    assert annotations["prometheus.io/path"] == "/actuator/prometheus"


@pytest.mark.parametrize("app", APPS)
def test_backstage_component_is_tagged_with_its_language(app: str) -> None:
    catalog = yaml.safe_load_all((ROOT / "services/samples" / app / "catalog-info.yaml").read_text())
    component = next(d for d in catalog if d["kind"] == "Component")
    assert component["metadata"]["name"] == app
    assert LANGUAGE[app] in component["metadata"]["tags"]


@pytest.mark.xfail(
    strict=True,
    reason="Every sample image is harbor.fawkes.local/...:latest: a latest tag (AGENTS.md §5) from Harbor, which is "
    "deferred. Build and push them to the platform registry and pin by digest or version (#2837).",
)
@pytest.mark.parametrize("app", APPS)
def test_image_is_pinned(app: str) -> None:
    assert not container(app)["image"].endswith(":latest")
