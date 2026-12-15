"""Platform services answer with the content that proves they work, not only a Ready pod (read-only).

Reaches each service through the API server's service proxy, so it needs no port-forward, exec or new
resources (#3113, AC-BETA-01 and 05). Run with `make test-live`.
"""

import json
import subprocess
from functools import cache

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
    return [f"{i['metadata']['namespace']}/{i['metadata']['name']}" for i in items if ready_condition(i) != "True"]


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
    assert not_ready("externalsecrets.external-secrets.io") == []


def test_every_secret_store_is_valid() -> None:
    assert not_ready("clustersecretstores.external-secrets.io") == []


@pytest.mark.xfail(
    strict=True,
    reason="fawkes/smart-alerting-tls asks Let's Encrypt for a .local name, which it refuses (#3134). "
    "Fix the host, then drop this marker.",
)
def test_every_certificate_is_ready() -> None:
    assert not_ready("certificates.cert-manager.io") == []


def test_cert_manager_webhook_has_a_ca_bundle() -> None:
    hook = kubectl_json("get", "validatingwebhookconfiguration", "cert-manager-webhook")
    assert all(w["clientConfig"].get("caBundle") for w in hook["webhooks"])


def test_no_rollout_is_degraded() -> None:
    rollouts = kubectl_json("get", "rollouts.argoproj.io", "-A")["items"]
    assert rollouts, "no Rollouts: progressive delivery is not running"
    degraded = {
        r["metadata"]["name"]: r["status"].get("phase") for r in rollouts if r["status"].get("phase") != "Healthy"
    }
    assert degraded == {}
