"""The pod inspector needs the bearer token and only lists allowlisted namespaces."""

from types import SimpleNamespace

import pytest
from app import main
from fastapi.testclient import TestClient


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(main, "MCP_K8S_TOKEN", "test-token")  # pragma: allowlist secret
    monkeypatch.setattr(main, "ALLOWED_NAMESPACES", {"fawkes"})
    return TestClient(main.app)


def test_pods_require_the_token(client: TestClient) -> None:
    assert client.get("/pods").status_code == 401
    assert client.get("/pods", headers={"Authorization": "Bearer wrong"}).status_code == 401


def test_pods_refuse_when_no_token_is_configured(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "MCP_K8S_TOKEN", "")
    response = client.get("/pods", headers={"Authorization": "Bearer test-token"})
    assert response.status_code == 503


def test_namespaces_outside_the_allowlist_are_forbidden(client: TestClient) -> None:
    response = client.get("/pods", params={"namespace": "kube-system"}, headers={"Authorization": "Bearer test-token"})
    assert response.status_code == 403


def test_an_allowed_namespace_lists_pods(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    pod = SimpleNamespace(
        metadata=SimpleNamespace(name="api-0", namespace="fawkes"),
        status=SimpleNamespace(phase="Running"),
    )

    class Api:
        def list_namespaced_pod(self, namespace: str) -> SimpleNamespace:
            assert namespace == "fawkes"
            return SimpleNamespace(items=[pod])

    monkeypatch.setattr(main.client, "CoreV1Api", Api)
    response = client.get("/pods", headers={"Authorization": "Bearer test-token"})
    assert response.status_code == 200
    assert response.json() == [{"name": "api-0", "namespace": "fawkes", "phase": "Running"}]
