"""Container logs reach Loki with their Kubernetes identity and Grafana can query them, on the cluster kubectl points at.

Read-only. Replaces tests/bdd/features/centralized-logging.feature; the collector's config is unit-tested in
tests/unit/test_otel_collector_config.py and its health in tests/smoke/test_otel_collector.py. Run with `make test-live`.
"""

import json
import subprocess
import urllib.parse
from functools import cache

import pytest
import yaml

pytestmark = pytest.mark.smoke

LOKI = "/api/v1/namespaces/logging/services/loki:3100/proxy"


def raw(path: str) -> str:
    return subprocess.check_output(["kubectl", "get", "--raw", path], text=True, timeout=60)


@cache
def logs(namespace: str, pipeline: str = "") -> dict:
    query = f'{{service_name=~".+"}} | k8s_namespace_name="{namespace}" {pipeline}'
    params = urllib.parse.urlencode({"query": query, "since": "10m", "limit": 50})
    return json.loads(raw(f"{LOKI}/loki/api/v1/query_range?{params}"))["data"]


def test_loki_is_ready() -> None:
    assert raw(f"{LOKI}/ready").strip() == "ready"


def test_recent_container_logs_are_in_loki_with_pod_namespace_and_container() -> None:
    streams = [r["stream"] for r in logs("monitoring")["result"]]
    assert streams, "no logs from the monitoring namespace in the last 10 minutes"
    for stream in streams:
        assert {"k8s_pod_name", "k8s_namespace_name", "k8s_container_name"} <= stream.keys()


def test_a_namespace_query_runs_within_three_seconds() -> None:
    assert logs("monitoring")["stats"]["summary"]["execTime"] < 3


@pytest.mark.xfail(
    strict=True,
    reason="k8sattributes never matches a log to its pod: attributes/logs sets k8s.pod.name on the log record, but "
    "pod_association reads resource attributes. So no log has k8s.deployment.name or app labels, and every stream's "
    "service_name is unknown_service (#2834).",
)
def test_logs_from_a_deployment_carry_its_name() -> None:
    assert logs("monitoring", '| k8s_deployment_name!=""')["result"]


def test_grafana_has_a_loki_datasource_for_the_loki_service() -> None:
    items = json.loads(
        subprocess.check_output(
            ["kubectl", "-n", "monitoring", "get", "cm", "-l", "grafana_datasource=1", "-o", "json"], timeout=60
        )
    )["items"]
    sources = [d for i in items for v in i["data"].values() for d in yaml.safe_load(v).get("datasources", [])]
    assert [d["url"] for d in sources if d["type"] == "loki"] == ["http://loki.logging.svc.cluster.local:3100"]
