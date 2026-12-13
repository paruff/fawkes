"""No Tekton control-plane Deployment tolerates Spot nodes (#2510)."""

import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

TEKTON = Path(__file__).resolve().parents[2] / "platform/apps/tekton"
SPOT_TAINT = "kubernetes.azure.com/scalesetpriority"


@pytest.mark.skipif(not shutil.which("kubectl"), reason="kubectl renders the kustomization")
def test_no_tekton_deployment_tolerates_spot() -> None:
    """Controllers and webhooks must not land on a node that AKS can evict (user pool is Regular since #2506)."""
    rendered = subprocess.run(["kubectl", "kustomize", str(TEKTON)], capture_output=True, text=True, check=True).stdout
    deployments = [doc for doc in yaml.safe_load_all(rendered) if doc and doc["kind"] == "Deployment"]
    assert deployments, "the kustomization rendered no Deployments, so this test would pass for nothing"
    spot_tolerant = [
        doc["metadata"]["name"]
        for doc in deployments
        if any(t.get("key") == SPOT_TAINT for t in doc["spec"]["template"]["spec"].get("tolerations") or [])
    ]
    assert spot_tolerant == [], f"these Deployments tolerate Spot: {spot_tolerant}"
