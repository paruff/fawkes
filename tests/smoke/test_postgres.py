"""The shared Postgres cluster is healthy, stored on bound volumes and serving TLS, on the cluster kubectl points at.

Read-only. Replaces tests/bdd/features/postgresql-deployment.feature; manifest checks are in
tests/unit/test_postgres_shared_cluster.py. Run with `make test-live`.
"""

import json
import re
import socket
import struct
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


def ssl_request_answer(port: int) -> bytes:
    """Send Postgres's SSLRequest; the server answers one byte: S if it offers TLS, N if not."""
    with socket.create_connection(("127.0.0.1", port), timeout=30) as conn:
        conn.sendall(struct.pack("!ii", 8, 80877103))
        return conn.recv(1)


def test_server_offers_tls() -> None:
    """Read-only: asks the read-write service over a port-forward, no exec into the pod (#3485)."""
    assert status()["certificates"]["serverTLSSecret"]
    forward = subprocess.Popen(
        ["kubectl", "-n", NS, "port-forward", f"svc/{NAME}-rw", ":5432"], stdout=subprocess.PIPE, text=True
    )
    try:
        assert forward.stdout
        port = re.search(r"127\.0\.0\.1:(\d+)", forward.stdout.readline())
        assert port, "port-forward did not start"
        assert ssl_request_answer(int(port[1])) == b"S"
    finally:
        forward.terminate()
        forward.wait(timeout=10)
