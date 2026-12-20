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


def shared_db() -> dict:
    cluster = yaml.safe_load((ROOT / "platform/apps/postgresql/db-shared-dev-cluster.yaml").read_text())
    return cluster["spec"]["resources"]


@pytest.mark.parametrize(
    ("resources", "ceiling"),
    [(backstage, 150), (weaviate, 100), (transformers, 150), (shared_db, 250)],
    ids=["backstage", "weaviate", "text2vec-transformers", "db-shared-dev"],
)
def test_cpu_request_fits_measured_use(resources, ceiling: int) -> None:
    """Each used under 10m CPU when measured; the limit, not the request, covers bursts."""
    found = resources()
    assert millicores(found["requests"]["cpu"]) <= ceiling
    assert millicores(found["limits"]["cpu"]) >= 1000
