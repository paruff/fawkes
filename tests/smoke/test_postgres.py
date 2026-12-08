"""The shared Postgres cluster is healthy, stored on bound volumes and serving TLS, on the cluster kubectl points at.

Read-only. Replaces tests/bdd/features/postgresql-deployment.feature; manifest checks are in
tests/unit/test_postgres_shared_cluster.py. Run with `make test-live`.
"""

import json
import subprocess
from functools import cache

import pytest

pytestmark = pytest.mark.smoke

NS = "fawkes"
NAME = "db-shared-dev"


@cache
def kubectl(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", "-n", NS, *args, "-o", "json"], timeout=60))


def status() -> dict:
    return kubectl("get", "clusters.postgresql.cnpg.io", NAME)["status"]


def test_cluster_is_healthy_with_every_instance_ready() -> None:
    assert status()["phase"] == "Cluster in healthy state"
    assert status()["readyInstances"] == status()["instances"] > 0


def test_every_managed_role_is_reconciled() -> None:
    wanted = {r["name"] for r in kubectl("get", "clusters.postgresql.cnpg.io", NAME)["spec"]["managed"]["roles"]}
    assert wanted <= set(status()["managedRolesStatus"]["byStatus"].get("reconciled", []))


def test_each_instance_has_a_bound_volume() -> None:
    pvcs = kubectl("get", "pvc", "-l", f"cnpg.io/cluster={NAME}")["items"]
    assert len(pvcs) == status()["instances"]
    assert all(p["status"]["phase"] == "Bound" for p in pvcs)


def test_server_offers_tls() -> None:
    assert status()["certificates"]["serverTLSSecret"]
    show_ssl = ["exec", status()["currentPrimary"], "-c", "postgres", "--", "psql", "-tAc", "show ssl"]
    assert subprocess.check_output(["kubectl", "-n", NS, *show_ssl], text=True, timeout=60).strip() == "on"
