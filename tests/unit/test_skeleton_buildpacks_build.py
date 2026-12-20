"""Scaffolded services build with Cloud Native Buildpacks, like the golden paths (#3220).

The skeletons' own pipelines call the `buildpacks-build` Task instead of running kaniko on
a Dockerfile, so the skeletons carry no Dockerfile. A Buildpacks image keeps the app and
its runtime under /workspace and /layers, owned by the builder's CNB user and group 1001,
so the skeleton Deployments run as that user.
"""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
LANGUAGES = {
    "python-service": ["BP_CPYTHON_VERSION=3.13.*"],
    "nodejs-service": ["BP_NODE_VERSION=24.*"],
    # The Java skeleton attaches the OpenTelemetry agent with runtime-attach, which needs a JDK.
    "java-service": ["BP_JVM_VERSION=21", "BP_JVM_TYPE=JDK"],
}


def skeleton(name: str) -> Path:
    return ROOT / "templates" / name / "skeleton"


def build_task(name: str) -> dict:
    # An unquoted ${{ values.x }} is a YAML mapping, so swap each placeholder for a plain word.
    text = re.sub(r"\$\{\{\s*values\.(\w+)[^}]*\}\}", r"TPL_\1", (skeleton(name) / "tekton-pipeline.yaml").read_text())
    pipeline = next(d for d in yaml.safe_load_all(text) if d and d.get("kind") == "Pipeline")
    return next(t for t in pipeline["spec"]["tasks"] if t["name"] == "build-and-push")


def pod_security(name: str) -> tuple[dict, list[dict]]:
    text = re.sub(
        r"\$\{\{\s*values\.(\w+)[^}]*\}\}", r"TPL_\1", (skeleton(name) / "k8s" / "deployment.yaml").read_text()
    )
    doc = next(d for d in yaml.safe_load_all(text) if d and d.get("kind") == "Deployment")
    spec = doc["spec"]["template"]["spec"]
    return spec["securityContext"], [c.get("securityContext", {}) for c in spec["containers"]]


@pytest.mark.parametrize("name", sorted(LANGUAGES))
def test_skeleton_builds_with_the_buildpacks_task(name: str) -> None:
    build = build_task(name)
    assert build["taskRef"] == {"name": "buildpacks-build"}
    assert "taskSpec" not in build
    params = {p["name"]: p["value"] for p in build["params"]}
    assert params["image"] == "$(params.image-name):$(tasks.fetch-source.results.short-sha)"
    env = params["build-env"].split()
    for setting in LANGUAGES[name]:
        assert setting in env, setting
    assert "BP_RUNTIME_CERT_BINDING_DISABLED=true" in env


@pytest.mark.parametrize("name", sorted(LANGUAGES))
def test_skeleton_has_no_dockerfile_or_kaniko(name: str) -> None:
    assert not (skeleton(name) / "Dockerfile").exists()
    assert "kaniko" not in (skeleton(name) / "tekton-pipeline.yaml").read_text().lower()


@pytest.mark.parametrize("name", sorted(LANGUAGES))
def test_skeleton_runs_as_the_buildpacks_user(name: str) -> None:
    pod, containers = pod_security(name)
    assert {k: pod.get(k) for k in ("runAsUser", "runAsGroup", "fsGroup")} == {
        "runAsUser": 1001,
        "runAsGroup": 1001,
        "fsGroup": 1001,
    }
    assert pod.get("runAsNonRoot") is True
    for container in containers:
        assert container.get("runAsUser", 1001) == 1001


def test_java_skeleton_attaches_the_tracing_agent_and_exports_over_grpc() -> None:
    app = (skeleton("java-service") / "src/main/java/com/fawkes/app/Application.java").read_text()
    assert app.index("RuntimeAttach.attachJavaagentToCurrentJvm();") < app.index("SpringApplication.run(")
    assert "<artifactId>opentelemetry-runtime-attach</artifactId>" in (skeleton("java-service") / "pom.xml").read_text()
    text = re.sub(
        r"\$\{\{\s*values\.(\w+)[^}]*\}\}", r"TPL_\1", (skeleton("java-service") / "k8s/deployment.yaml").read_text()
    )
    doc = next(d for d in yaml.safe_load_all(text) if d and d.get("kind") == "Deployment")
    (app_container,) = [c for c in doc["spec"]["template"]["spec"]["containers"] if c["name"] == "app"]
    env = {e["name"]: e.get("value") for e in app_container.get("env", [])}
    assert env.get("OTEL_SERVICE_NAME") == "TPL_name"
    assert env.get("OTEL_EXPORTER_OTLP_PROTOCOL") == "grpc"
    assert env.get("OTEL_METRICS_EXPORTER") == "none"
    assert env.get("OTEL_LOGS_EXPORTER") == "none"
    assert env.get("OTEL_EXPORTER_OTLP_ENDPOINT", "").endswith(":4317")
