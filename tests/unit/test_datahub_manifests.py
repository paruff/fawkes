"""DataHub's parked Application: what holds, and what stops it starting (KL-19).

Replaces tests/bdd/features/datahub-deployment.feature. DataHub is parked in platform/apps-deferred (#2643), so these
check the Application's Helm values; its UI, GraphQL, ingestion and lineage need a running DataHub.
"""

import re
from functools import cache
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


@cache
def app() -> dict:
    return yaml.safe_load((ROOT / "platform/apps-deferred/datahub/datahub-application.yaml").read_text())


def values() -> dict:
    return yaml.safe_load(app()["spec"]["source"]["helm"]["values"])


def stored_secrets() -> set[str]:
    return set(re.findall(r"^store fawkes (\S+)", (ROOT / "scripts/store-secrets.sh").read_text(), re.MULTILINE))


def test_chart_and_images_are_pinned() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+", app()["spec"]["source"]["targetRevision"])
    for component in ("datahub-gms", "datahub-frontend"):
        assert re.fullmatch(r"v\d+\.\d+\.\d+", values()[component]["image"]["tag"])


@pytest.mark.parametrize("component", ["datahub-gms", "datahub-frontend"])
def test_components_have_requests_and_limits(component: str) -> None:
    resources = values()[component]["resources"]
    assert all({"cpu", "memory"} <= resources[k].keys() for k in ("requests", "limits"))


def test_db_login_is_the_stored_datahub_login() -> None:
    sql = values()["global"]["sql"]["datasource"]
    assert sql["username"] == "datahub_user"
    assert sql["password"] == {"secretRef": "db-datahub-credentials", "secretKey": "password"}
    assert re.search(
        r"^store fawkes db-datahub-credentials db_login datahub_user datahub$",
        (ROOT / "scripts/store-secrets.sh").read_text(),
        re.MULTILINE,
    )


@pytest.mark.xfail(
    strict=True,
    reason="The DB host is db-datahub-dev-rw, a cluster that no longer exists; the datahub database lives on the "
    "shared db-shared-dev cluster (#2643 parked DataHub) (#2837).",
)
def test_db_host_is_the_shared_cluster() -> None:
    assert values()["global"]["sql"]["datasource"]["host"].startswith("db-shared-dev-rw.")


@pytest.mark.xfail(
    strict=True,
    reason="The search backend is OpenSearch in the logging namespace, which is deferred (Loki replaced it, ADR-035) (#2837).",
)
def test_search_backend_is_deployed() -> None:
    host = values()["global"]["elasticsearch"]["host"]
    live = (ROOT / "platform/apps").rglob("*.yaml")
    assert any(host.split(".")[0] in p.read_text() for p in live)


@pytest.mark.xfail(strict=True, reason="datahub-frontend-secret, which the frontend reads, is never stored (#2837).")
def test_every_secret_the_frontend_reads_is_stored() -> None:
    env = values()["datahub-frontend"]["extraEnvs"]
    refs = {e["valueFrom"]["secretKeyRef"]["name"] for e in env if "secretKeyRef" in e.get("valueFrom", {})}
    assert refs <= stored_secrets()
