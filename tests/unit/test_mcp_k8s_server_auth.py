"""Bearer-token check of the MCP Kubernetes server."""

import importlib.util
import pathlib

import pytest

pytest.importorskip("kubernetes")
HTTPException = pytest.importorskip("fastapi").HTTPException

SERVER = pathlib.Path(__file__).resolve().parents[2] / "infra" / "mcp-k8s-server" / "mcp_k8s_server.py"


@pytest.fixture
def server(monkeypatch):
    spec = importlib.util.spec_from_file_location("mcp_k8s_server", SERVER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "MCP_K8S_TOKEN", "test-mcp-token")
    return module


def test_valid_token_is_accepted(server):
    assert server.verify_token(authorization="Bearer test-mcp-token") is None


def test_wrong_token_is_rejected_with_401(server):
    with pytest.raises(HTTPException) as exc_info:
        server.verify_token(authorization="Bearer nope")
    assert exc_info.value.status_code == 401


def test_non_ascii_token_is_rejected_with_401_not_a_server_error(server):
    """hmac.compare_digest raises TypeError on a non-ASCII str, which would surface as a 500."""
    with pytest.raises(HTTPException) as exc_info:
        server.verify_token(authorization="Bearer café")
    assert exc_info.value.status_code == 401
