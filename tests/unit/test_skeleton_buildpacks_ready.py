"""The skeletons carry what a Buildpacks build needs (#3220).

A Buildpacks image has no Dockerfile, so its start command and environment come from
elsewhere: a Procfile for Python, and the Deployment for Node.js's service name.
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


def test_python_procfile_starts_uvicorn_on_the_service_port() -> None:
    # The same command the removed Dockerfile ran:
    # CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "${{ values.port }}"]
    procfile = (PYTHON / "Procfile").read_text().splitlines()
    assert procfile == ["web: uvicorn app.main:app --host 0.0.0.0 --port ${{ values.port }}"]


def test_node_deployment_names_the_service_for_tracing() -> None:
    assert _app_env(NODE / "k8s" / "deployment.yaml").get("OTEL_SERVICE_NAME") == "TPL_name"
