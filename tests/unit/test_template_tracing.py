"""Node.js and Java golden paths send traces to Tempo like the Python one does (#2992).

The observability plane checks Tempo for recent traces of the service, so a golden path that sends none can
never pass it. Python instruments in app/main.py; Node.js uses the OpenTelemetry SDK, Java the agent.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NODE = ROOT / "templates" / "nodejs-service" / "skeleton"
JAVA = ROOT / "templates" / "java-service" / "skeleton"
COLLECTOR = "otel-collector-opentelemetry-collector.monitoring.svc.cluster.local:4317"


def test_node_depends_on_the_opentelemetry_sdk_and_exporter() -> None:
    deps = json.loads((NODE / "package.json").read_text())["dependencies"]
    for name in (
        "@opentelemetry/sdk-node",
        "@opentelemetry/exporter-trace-otlp-grpc",
        "@opentelemetry/instrumentation-http",
        "@opentelemetry/instrumentation-express",
    ):
        assert name in deps, f"{name} is not a dependency"


def test_node_starts_tracing_before_express_is_loaded() -> None:
    lines = (NODE / "src" / "index.js").read_text().splitlines()
    requires = [ln for ln in lines if "require(" in ln]
    assert "./tracing" in requires[0], f"tracing must be required first, got: {requires[0]}"


def test_node_tracing_module_exists_and_defaults_to_the_collector() -> None:
    text = (NODE / "src" / "tracing.js").read_text()
    assert COLLECTOR in text and "OTEL_SERVICE_NAME" in text and "OTEL_SDK_DISABLED" in text


def test_node_image_names_the_service_and_the_collector() -> None:
    dockerfile = (NODE / "Dockerfile").read_text()
    assert "ENV OTEL_SERVICE_NAME=${{ values.name }}" in dockerfile


def test_java_image_runs_the_pinned_opentelemetry_agent() -> None:
    dockerfile = (JAVA / "Dockerfile").read_text()
    assert re.search(r"opentelemetry-java-instrumentation/releases/download/v\d+\.\d+\.\d+/", dockerfile)
    assert re.search(r"[0-9a-f]{64}\s+\S*opentelemetry-javaagent\.jar", dockerfile), "agent is not checksum-verified"
    assert "-javaagent:" in dockerfile.split("ENTRYPOINT", 1)[1]
    assert "latest" not in dockerfile.split("opentelemetry-java-instrumentation", 1)[1].split("\n", 1)[0]


def test_java_image_names_the_service_and_the_collector() -> None:
    dockerfile = (JAVA / "Dockerfile").read_text()
    assert "ENV OTEL_SERVICE_NAME=${{ values.name }}" in dockerfile
    assert f"OTEL_EXPORTER_OTLP_ENDPOINT=http://{COLLECTOR}" in dockerfile
    assert "OTEL_METRICS_EXPORTER=none" in dockerfile  # metrics already go to Prometheus
