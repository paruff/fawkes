"""The skeletons carry what a Buildpacks build needs before the build switches (#3220).

A Buildpacks image ignores the Dockerfile, so its start command and environment must
come from elsewhere: a Procfile for Python, and the Deployment for Node.js's service name.
Kaniko still builds from the Dockerfile until each language's switch PR, so these files
change nothing on their own.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "templates" / "python-service" / "skeleton"
NODE = ROOT / "templates" / "nodejs-service" / "skeleton"


def _app_env(deployment: Path) -> dict:
    # An unquoted ${{ values.x }} is a YAML mapping, so swap each placeholder for a plain word.
    text = re.sub(r"\$\{\{\s*values\.(\w+)[^}]*\}\}", r"TPL_\1", deployment.read_text())
    doc = yaml.safe_load(text)
    container = next(c for c in doc["spec"]["template"]["spec"]["containers"] if c["name"] == "app")
    return {e["name"]: e.get("value") for e in container.get("env", [])}


def test_python_procfile_starts_the_same_command_as_the_dockerfile() -> None:
    procfile = (PYTHON / "Procfile").read_text().splitlines()
    assert procfile == ["web: uvicorn app.main:app --host 0.0.0.0 --port ${{ values.port }}"]
    dockerfile = (PYTHON / "Dockerfile").read_text()
    assert 'CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "${{ values.port }}"]' in dockerfile


def test_node_deployment_names_the_service_for_tracing() -> None:
    assert _app_env(NODE / "k8s" / "deployment.yaml").get("OTEL_SERVICE_NAME") == "TPL_name"
