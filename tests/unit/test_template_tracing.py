"""Node.js and Java golden paths send traces to Tempo like the Python one does (#2992).

The observability plane checks Tempo for recent traces of the service, so a golden path that sends none can
never pass it. Python instruments in app/main.py; Node.js uses the OpenTelemetry SDK, Java the agent, which
the app attaches itself because Buildpacks images have no Dockerfile to add it (#3220).
"""

import json
import re
from pathlib import Path

import yaml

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


def _app_env(skeleton: Path) -> dict:
    # An unquoted ${{ values.x }} is a YAML mapping, so swap each placeholder for a plain word.
    text = re.sub(r"\$\{\{\s*values\.(\w+)[^}]*\}\}", r"TPL_\1", (skeleton / "k8s" / "deployment.yaml").read_text())
    doc = next(d for d in yaml.safe_load_all(text) if d and d.get("kind") == "Deployment")
    (app,) = [c for c in doc["spec"]["template"]["spec"]["containers"] if c["name"] == "app"]
    return {e["name"]: e.get("value") for e in app.get("env", [])}


def test_node_deployment_names_the_service() -> None:
    assert _app_env(NODE).get("OTEL_SERVICE_NAME") == "TPL_name"


def test_java_attaches_the_pinned_opentelemetry_agent() -> None:
    pom = (JAVA / "pom.xml").read_text()
    match = re.search(r"<artifactId>opentelemetry-runtime-attach</artifactId>\s*<version>([^<]+)</version>", pom)
    assert match, "the runtime-attach library is not a pinned dependency"
    assert "latest" not in match[1] and "SNAPSHOT" not in match[1]
    app = (JAVA / "src/main/java/com/fawkes/app/Application.java").read_text()
    assert app.index("RuntimeAttach.attachJavaagentToCurrentJvm();") < app.index("SpringApplication.run(")


def test_java_deployment_names_the_service_and_the_collector() -> None:
    env = _app_env(JAVA)
    assert env.get("OTEL_SERVICE_NAME") == "TPL_name"
    assert env.get("OTEL_EXPORTER_OTLP_ENDPOINT") == f"http://{COLLECTOR}"
    assert env.get("OTEL_METRICS_EXPORTER") == "none"  # metrics already go to Prometheus
