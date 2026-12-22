"""Idle workloads must not reserve CPU they don't use: on 2026-12-19 KubeCPUOvercommit fired at 2.40 CPU over."""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


def helm_values(path: str) -> dict:
    app = yaml.safe_load((ROOT / path).read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])


def millicores(cpu: str | int) -> int:
    text = str(cpu)
    return int(text[:-1]) if text.endswith("m") else int(float(text) * 1000)


def backstage() -> dict:
    return helm_values("platform/apps/backstage/backstage-application.yaml")["backstage"]["resources"]


def weaviate() -> dict:
    return helm_values("extensions/ai/weaviate-application.yaml")["resources"]


def transformers() -> dict:
    return helm_values("extensions/ai/weaviate-application.yaml")["modules"]["text2vec-transformers"]["resources"]


def smart_alerting() -> dict:
    docs = yaml.safe_load_all((ROOT / "services/smart-alerting/k8s/deployment.yaml").read_text())
    deployment = next(d for d in docs if d and d.get("kind") == "Deployment")
    return deployment["spec"]["template"]["spec"]["containers"][0]["resources"]


def loki() -> dict:
    app = yaml.safe_load((ROOT / "platform/apps/loki/loki-application.yaml").read_text())
    return app["spec"]["source"]["helm"]["valuesObject"]["singleBinary"]["resources"]


def tempo() -> dict:
    return helm_values("platform/apps/tempo/tempo-application.yaml")["tempo"]["resources"]


def grafana() -> dict:
    return helm_values("platform/apps/prometheus/prometheus-application.yaml")["grafana"]["resources"]


def shared_db() -> dict:
    cluster = yaml.safe_load((ROOT / "platform/apps/postgresql/db-shared-dev-cluster.yaml").read_text())
    return cluster["spec"]["resources"]


@pytest.mark.parametrize(
    ("resources", "ceiling"),
    [
        (backstage, 50),
        (weaviate, 100),
        (transformers, 150),
        (shared_db, 100),
        (smart_alerting, 100),
        (loki, 100),
        (tempo, 100),
        (grafana, 50),
    ],
    ids=[
        "backstage",
        "weaviate",
        "text2vec-transformers",
        "db-shared-dev",
        "smart-alerting",
        "loki",
        "tempo",
        "grafana",
    ],
)
def test_cpu_request_fits_measured_use(resources, ceiling: int) -> None:
    """Each used under 10m CPU when measured; the limit, not the request, covers bursts."""
    found = resources()
    assert millicores(found["requests"]["cpu"]) <= ceiling
    assert millicores(found["limits"]["cpu"]) >= 500
