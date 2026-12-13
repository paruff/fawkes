"""The deferred experimentation deployment is wired to the shared Postgres, scraped, probed and drainable (KL-19).

Replaces the deployment scenarios of tests/bdd/features/experimentation.feature; its behaviour scenarios (create,
start/stop, sticky assignment, traffic share, conversions, significance, recommendations) are service tests in
services/experimentation/tests/unit (#2673).
"""

import re
from functools import cache
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "services/experimentation/app"


@cache
def docs() -> dict[str, dict]:
    found = yaml.safe_load_all((ROOT / "platform/apps-deferred/experimentation/deployment.yaml").read_text())
    return {d["kind"]: d for d in found if d}


def container() -> dict:
    return docs()["Deployment"]["spec"]["template"]["spec"]["containers"][0]


def env() -> dict[str, dict]:
    return {e["name"]: e for e in container()["env"]}


def test_database_url_is_the_stored_experiment_login() -> None:
    assert env()["DATABASE_URL"]["valueFrom"]["secretKeyRef"] == {"name": "db-experiment-credentials", "key": "uri"}
    assert re.search(
        r"^store fawkes db-experiment-credentials db_login experiment_user experiment$",
        (ROOT / "scripts/store-secrets.sh").read_text(),
        re.MULTILINE,
    )
    assert 'os.getenv(\n    "DATABASE_URL"' in (APP / "database.py").read_text()


def test_config_points_at_the_shared_cluster_database() -> None:
    config = docs()["ConfigMap"]["data"]
    assert (config["DATABASE_HOST"], config["DATABASE_NAME"]) == (
        "db-shared-dev-rw.fawkes.svc.cluster.local",
        "experiment",
    )
    cluster = (ROOT / "platform/apps/postgresql/db-shared-dev-cluster.yaml").read_text()
    assert "CREATE DATABASE experiment OWNER experiment_user;" in cluster


def test_probes_and_metrics_hit_routes_the_app_serves() -> None:
    main = (APP / "main.py").read_text()
    for probe in ("livenessProbe", "readinessProbe"):
        assert f'@app.get("{container()[probe]["httpGet"]["path"]}")' in main
    endpoint = docs()["ServiceMonitor"]["spec"]["endpoints"][0]
    assert f'app.mount("{endpoint["path"]}"' in main
    assert endpoint["port"] in {p["name"] for p in docs()["Service"]["spec"]["ports"]}


def test_service_monitor_and_service_select_the_pods() -> None:
    labels = docs()["Deployment"]["spec"]["template"]["metadata"]["labels"]
    assert docs()["Service"]["spec"]["selector"].items() <= labels.items()
    assert (
        docs()["ServiceMonitor"]["spec"]["selector"]["matchLabels"].items()
        <= docs()["Service"]["metadata"]["labels"].items()
    )


def test_requests_and_limits_are_set() -> None:
    assert all({"cpu", "memory"} <= container()["resources"][k].keys() for k in ("requests", "limits"))


def test_disruption_budget_leaves_room_to_drain() -> None:
    assert docs()["PodDisruptionBudget"]["spec"]["minAvailable"] < docs()["Deployment"]["spec"]["replicas"]


@pytest.mark.xfail(
    strict=True,
    reason="experimentation-secret commits a placeholder ADMIN_TOKEN in plain text; anyone who reads the repo can "
    "create and change experiments. Source it from OpenBao via an ExternalSecret (#2844).",
)
def test_admin_token_is_not_committed() -> None:
    assert "Secret" not in docs()
