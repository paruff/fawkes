"""The running AKS cluster matches infra/azure and is secured as declared, read-only via `az` and `kubectl`.

Replaces the live scenarios of tests/bdd/features/azure_aks_provisioning.feature. Skips when the cluster is
not AKS (e.g. the LAN k3s), and the Azure checks skip without an `az` login. Run with `make test-live`.
"""

import json
import re
import subprocess
from functools import cache
from pathlib import Path

import pytest

pytestmark = pytest.mark.smoke

ROOT = Path(__file__).resolve().parents[2]
VARIABLES = (ROOT / "infra/azure/variables.tf").read_text()


def default(variable: str) -> str:
    match = re.search(rf'variable "{variable}" {{.*?default\s*=\s*"?([^"\n]+)"?', VARIABLES, re.DOTALL)
    assert match, variable
    return match[1].strip()


@cache
def aks() -> dict:
    nodes = json.loads(subprocess.check_output(["kubectl", "get", "nodes", "-o", "json"], timeout=60))["items"]
    if not all(n["spec"].get("providerID", "").startswith("azure://") for n in nodes):
        pytest.skip("not an AKS cluster")
    # The AKS smoke workflow logs in to kubectl only (#3485).
    if subprocess.run(["az", "account", "show"], check=False, capture_output=True, timeout=60).returncode != 0:
        pytest.skip("no Azure CLI login in this run, so the cluster's Azure settings can't be read (#3485)")
    context = subprocess.check_output(["kubectl", "config", "current-context"], text=True, timeout=30).strip()
    clusters = json.loads(subprocess.check_output(["az", "aks", "list", "-o", "json"], timeout=120))
    matches = [c for c in clusters if c["name"] == context]
    assert matches, f"no AKS cluster named {context} in the current subscription"
    return matches[0]


def pool(mode: str) -> dict:
    return next(p for p in aks()["agentPoolProfiles"] if p["mode"] == mode)


def test_uses_a_managed_identity_not_a_service_principal() -> None:
    assert aks()["identity"]["type"] == "SystemAssigned"
    assert aks()["servicePrincipalProfile"]["clientId"] == "msi"


def test_rbac_with_entra_id_and_azure_rbac() -> None:
    assert aks()["enableRbac"] is True
    assert aks()["aadProfile"]["enableAzureRbac"] is True


def test_network_matches_terraform() -> None:
    network = aks()["networkProfile"]
    assert network["networkPlugin"] == "azure"
    assert network["networkPolicy"] == default("network_policy")
    assert network["serviceCidr"] == default("service_cidr")


def test_node_pools_match_terraform() -> None:
    assert pool("System")["count"] == int(default("system_node_pool_count"))
    assert pool("User")["enableAutoScaling"] is True


def test_every_node_is_ready() -> None:
    nodes = json.loads(subprocess.check_output(["kubectl", "get", "nodes", "-o", "json"], timeout=60))["items"]
    ready = [c["status"] for n in nodes for c in n["status"]["conditions"] if c["type"] == "Ready"]
    assert ready and set(ready) == {"True"}
