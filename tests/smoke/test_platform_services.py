"""Platform services answer with the content that proves they work, not only a Ready pod (read-only).

Reaches each service through the API server's service proxy, so it needs no port-forward, exec or new
resources (#3113, AC-BETA-01 and 05). Run with `make test-live`.
"""

import json
import subprocess
from functools import cache

import lan_scope
import pytest

pytestmark = pytest.mark.smoke


@cache
def kubectl_json(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=60))


@cache
def proxy_get(namespace: str, service: str, path: str) -> str:
    """GET through the service proxy; `service` is `[scheme:]name:port`, `path` starts with `/`."""
    return subprocess.check_output(
        ["kubectl", "get", "--raw", f"/api/v1/namespaces/{namespace}/services/{service}/proxy{path}"],
        timeout=60,
        text=True,
    )


def ready_condition(item: dict) -> str:
    conditions = item.get("status", {}).get("conditions", [])
    return next((c["status"] for c in conditions if c["type"] == "Ready"), "Missing")


def not_ready(kind: str) -> list[str]:
    items = kubectl_json("get", kind, "-A")["items"]
    assert items, f"no {kind}: nothing is being checked"
    # Cluster-scoped kinds (ClusterSecretStore) have no namespace: name them alone.
    return [
        "/".join(filter(None, (i["metadata"].get("namespace"), i["metadata"]["name"])))
        for i in items
        if ready_condition(i) != "True"
    ]


def test_openbao_is_initialized_and_unsealed() -> None:
    status = json.loads(proxy_get("openbao", "http:openbao:http", "/v1/sys/seal-status"))
    assert status["initialized"] is True
    assert status["sealed"] is False


def test_prometheus_is_ready_and_has_samples() -> None:
    assert "Ready" in proxy_get("monitoring", "prometheus-operated:9090", "/-/ready")
    result = json.loads(proxy_get("monitoring", "prometheus-operated:9090", "/api/v1/query?query=up"))
    assert result["status"] == "success"
    assert result["data"]["result"], "`up` returned no samples: nothing is being scraped"


def test_argocd_server_reports_its_version() -> None:
    assert json.loads(proxy_get("argocd", "argocd-server:80", "/api/version"))["Version"].startswith("v")


def test_every_external_secret_is_synced() -> None:
    assert lan_scope.split(not_ready("externalsecrets.external-secrets.io"), lan_scope.LAN_OPTIONAL_SECRETS) == []


def test_every_secret_store_is_valid() -> None:
    assert not_ready("clustersecretstores.external-secrets.io") == []


def test_every_certificate_is_ready() -> None:
    assert lan_scope.split(not_ready("certificates.cert-manager.io"), lan_scope.LAN_OPTIONAL_CERTIFICATES) == []


def test_cert_manager_webhook_has_a_ca_bundle() -> None:
    hook = kubectl_json("get", "validatingwebhookconfiguration", "cert-manager-webhook")
    assert all(w["clientConfig"].get("caBundle") for w in hook["webhooks"])


def test_no_rollout_is_degraded() -> None:
    rollouts = kubectl_json("get", "rollouts.argoproj.io", "-A")["items"]
    assert rollouts, "no Rollouts: progressive delivery is not running"
    degraded = {
        r["metadata"]["name"]: r["status"].get("phase") for r in rollouts if r["status"].get("phase") != "Healthy"
    }
    # On the LAN only the required applications' Rollouts count (the golden paths aren't required there yet, #2903).
    required = lan_scope.required_apps()
    if required is not None:
        owner = {r["metadata"]["name"]: app_of(r) for r in rollouts}
        why = "its application isn't in scripts/lib/lan-required-apps.txt"
        optional = {name: why for name in degraded if owner[name] not in required}
        failing = set(lan_scope.split(list(degraded), optional))
        degraded = {name: phase for name, phase in degraded.items() if name in failing}
    assert degraded == {}


def app_of(item: dict) -> str:
    """The Argo CD application that owns a resource: its tracking label, else its own name."""
    return item["metadata"].get("labels", {}).get("argocd.argoproj.io/instance", item["metadata"]["name"])
