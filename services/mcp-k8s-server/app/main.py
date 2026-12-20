import hmac
import os

from fastapi import Depends, FastAPI, Header, HTTPException
from kubernetes import client, config

app = FastAPI(title="MCP K8s Inspector", version="0.1.0")

# Only these namespaces may be inspected; comma-separated, default the platform namespace.
ALLOWED_NAMESPACES = {n.strip() for n in os.getenv("MCP_K8S_NAMESPACES", "fawkes").split(",") if n.strip()}
# No default: without MCP_K8S_TOKEN the pod-listing route refuses every request.
MCP_K8S_TOKEN = os.getenv("MCP_K8S_TOKEN", "")


def verify_token(authorization: str | None = Header(None)) -> None:
    """Require the shared bearer token; fail closed when it is not configured."""
    if not MCP_K8S_TOKEN:
        raise HTTPException(status_code=503, detail="MCP_K8S_TOKEN is not configured")

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header")

    if not hmac.compare_digest(authorization.removeprefix("Bearer "), MCP_K8S_TOKEN):
        raise HTTPException(status_code=401, detail="Invalid API token")


@app.on_event("startup")
def init_k8s():
    try:
        config.load_incluster_config()
    except Exception:
        config.load_kube_config()


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/pods")
def list_pods(namespace: str = "fawkes", _: None = Depends(verify_token)):
    if namespace not in ALLOWED_NAMESPACES:
        raise HTTPException(status_code=403, detail=f"Namespace {namespace} is not allowed")

    v1 = client.CoreV1Api()
    pods = v1.list_namespaced_pod(namespace).items
    return [
        {
            "name": p.metadata.name,
            "namespace": p.metadata.namespace,
            "phase": p.status.phase,
        }
        for p in pods
    ]
