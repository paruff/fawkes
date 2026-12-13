"""Focalboard's manifests wire it to the shared Postgres, persist files, and are routed and hardened (KL-19).

Replaces tests/bdd/features/focalboard-deployment.feature. Focalboard is in platform/apps-deferred, so these check the
manifests; behaviour on a running server belongs in `make test-live` once it is activated.
"""

import json
import re
from functools import cache
from pathlib import Path
from urllib.parse import urlparse

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "platform/apps-deferred/focalboard"


@cache
def docs() -> dict[str, dict]:
    files = yaml.safe_load((APP / "kustomization.yaml").read_text())["resources"]
    found = [d for f in files for d in yaml.safe_load_all((APP / f).read_text()) if d]
    return {d["kind"]: d for d in found}


def pod() -> dict:
    return docs()["Deployment"]["spec"]["template"]


def app() -> dict:
    return next(c for c in pod()["spec"]["containers"] if c["name"] == "focalboard")


def config() -> dict:
    return json.loads(docs()["ConfigMap"]["data"]["config.json"])


def test_app_image_is_pinned() -> None:
    assert re.fullmatch(r"mattermost/focalboard:\d+\.\d+\.\d+", app()["image"])


def test_app_container_has_requests_and_limits() -> None:
    assert set(app()["resources"]) == {"requests", "limits"}
    assert all({"cpu", "memory"} <= set(v) for v in app()["resources"].values())


@pytest.mark.xfail(
    strict=True, reason="The busybox config-processor init container has no resource requests or limits (#2826)."
)
def test_every_container_has_limits() -> None:
    assert all(
        "limits" in c.get("resources", {}) for c in pod()["spec"]["initContainers"] + pod()["spec"]["containers"]
    )


@pytest.mark.parametrize("container", ["containers", "initContainers"])
def test_containers_are_hardened(container: str) -> None:
    for c in pod()["spec"][container]:
        ctx = c["securityContext"]
        assert ctx["runAsNonRoot"] and ctx["readOnlyRootFilesystem"] and not ctx["allowPrivilegeEscalation"]
        assert ctx["capabilities"]["drop"] == ["ALL"]


def test_boards_are_stored_in_the_shared_postgres_focalboard_database() -> None:
    db = urlparse(config()["dbconfig"])
    assert config()["dbtype"] == "postgres"
    assert (db.hostname, db.port, db.path, db.username) == (
        "db-shared-dev-rw.fawkes.svc.cluster.local",
        5432,
        "/focalboard",
        "focalboard_user",
    )
    assert "sslmode=require" in db.query
    cluster = (ROOT / "platform/apps/postgresql/db-shared-dev-cluster.yaml").read_text()
    assert "CREATE DATABASE focalboard OWNER focalboard_user;" in cluster


def test_db_password_comes_from_the_provisioned_login() -> None:
    env = {e["name"]: e for c in pod()["spec"]["initContainers"] for e in c.get("env", [])}
    assert env["POSTGRES_PASSWORD"]["valueFrom"]["secretKeyRef"] == {
        "name": "db-focalboard-credentials",
        "key": "password",
    }
    assert re.search(
        r"^store fawkes db-focalboard-credentials db_login focalboard_user focalboard$",
        (ROOT / "scripts/store-secrets.sh").read_text(),
        re.MULTILINE,
    )


def test_uploaded_files_are_on_the_persistent_volume() -> None:
    mounts = {m["mountPath"]: m["name"] for m in app()["volumeMounts"]}
    volumes = {v["name"]: v for v in pod()["spec"]["volumes"]}
    data = volumes[mounts["/opt/focalboard/" + config()["filespath"].removeprefix("./")]]
    assert data["persistentVolumeClaim"]["claimName"] == docs()["PersistentVolumeClaim"]["metadata"]["name"]


@pytest.mark.xfail(
    strict=True,
    reason="The PVC pins storageClassName 'standard', which AKS does not have (#1751), so it never binds there. "
    "Omit it to use the cluster default, as db-shared-dev does (#2826).",
)
def test_pvc_uses_the_default_storage_class() -> None:
    assert "storageClassName" not in docs()["PersistentVolumeClaim"]["spec"]


@pytest.mark.parametrize("probe", ["livenessProbe", "readinessProbe"])
def test_probes_hit_the_http_port(probe: str) -> None:
    assert app()[probe]["httpGet"]["port"] == "http"


def test_service_selects_the_pod_and_targets_named_ports() -> None:
    svc = docs()["Service"]["spec"]
    assert svc["selector"].items() <= pod()["metadata"]["labels"].items()
    named = {p["name"] for p in app()["ports"]}
    assert {p["targetPort"] for p in svc["ports"]} <= named


def test_ingress_routes_the_server_root_host_to_the_http_port() -> None:
    rule = docs()["Ingress"]["spec"]["rules"][0]
    backend = rule["http"]["paths"][0]["backend"]["service"]
    assert rule["host"] == urlparse(config()["serverRoot"]).hostname
    http_port = next(p["port"] for p in docs()["Service"]["spec"]["ports"] if p["name"] == "http")
    assert backend == {"name": docs()["Service"]["metadata"]["name"], "port": {"number": http_port}}


def test_metrics_listener_matches_the_metrics_port() -> None:
    metrics = next(p["containerPort"] for p in app()["ports"] if p["name"] == "metrics")
    assert config()["prometheus_address"] == f":{metrics}"


@pytest.mark.xfail(
    strict=True,
    reason="Metrics are advertised only by prometheus.io/* pod annotations, which the Prometheus Operator ignores; "
    "nothing scrapes Focalboard. Add a ServiceMonitor for the metrics port (#2826).",
)
def test_a_service_monitor_scrapes_focalboard() -> None:
    assert "ServiceMonitor" in docs()
