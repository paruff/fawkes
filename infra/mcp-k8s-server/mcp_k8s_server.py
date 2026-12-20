"""Read-only Kubernetes inspector service for MCP-style access.

Exposes simple HTTP endpoints to list Argo CD Applications and Kubernetes
workloads. Designed to run in-cluster with a least-privilege ServiceAccount.

Endpoints:
- GET /health
- GET /applications?namespace=fawkes
- GET /pods?namespace=fawkes

This code uses in-cluster config; if not available, it falls back to
local kubeconfig (useful for local testing).
"""

from __future__ import annotations

import hmac
import os
from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException
from kubernetes import client, config

ALLOWED_NAMESPACES = {n.strip() for n in os.getenv("MCP_K8S_NAMESPACES", "fawkes").split(",") if n.strip()}
MCP_K8S_TOKEN = os.getenv("MCP_K8S_TOKEN", "")


def verify_token(authorization: str | None = Header(None)) -> None:
    """Require the shared bearer token; fail closed when it is not configured."""
    if not MCP_K8S_TOKEN:
        raise HTTPException(status_code=503, detail="MCP_K8S_TOKEN is not configured")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header")
    if not hmac.compare_digest(authorization.removeprefix("Bearer ").encode(), MCP_K8S_TOKEN.encode()):
        raise HTTPException(status_code=401, detail="Invalid API token")


def _check_namespace(namespace: str) -> None:
    if namespace not in ALLOWED_NAMESPACES:
        raise HTTPException(status_code=403, detail=f"Namespace {namespace} is not allowed")


def _load_kubeconfig() -> None:
    try:
        config.load_incluster_config()
    except Exception:
        # Fall back to default kubeconfig for local testing
        config.load_kube_config()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    _load_kubeconfig()
    yield


app = FastAPI(title="MCP K8s Inspector", version="0.1.0", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/applications")
def list_applications(namespace: str = "fawkes", _: None = Depends(verify_token)) -> list[dict[str, Any]]:
    _check_namespace(namespace)
    try:
        co = client.CustomObjectsApi()
        data = co.list_namespaced_custom_object(
            group="argoproj.io",
            version="v1alpha1",
            namespace=namespace,
            plural="applications",
        )
    except Exception as e:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(e))
    items = []
    for item in data.get("items", []):
        meta = item.get("metadata", {})
        status = item.get("status", {})
        items.append(
            {
                "name": meta.get("name"),
                "namespace": meta.get("namespace"),
                "sync": status.get("sync", {}).get("status"),
                "health": status.get("health", {}).get("status"),
                "revision": status.get("sync", {}).get("revision"),
            }
        )
    return items


@app.get("/pods")
def list_pods(namespace: str = "fawkes", _: None = Depends(verify_token)) -> list[dict[str, Any]]:
    _check_namespace(namespace)
    try:
        v1 = client.CoreV1Api()
        resp = v1.list_namespaced_pod(namespace=namespace)
    except Exception as e:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(e))
    return [
        {
            "namespace": p.metadata.namespace,
            "name": p.metadata.name,
            "phase": p.status.phase,
            "node": (p.spec.node_name or ""),
        }
        for p in resp.items
    ]
