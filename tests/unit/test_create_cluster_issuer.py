"""Each cluster's setup makes its own letsencrypt-prod (#2629 question 2, step 2).

AKS gets the Let's Encrypt ACME issuer. k3s-lan can't pass HTTP-01, because Let's Encrypt can't reach the LAN, so
it gets a local CA under the same name and the shared Ingress manifests keep working on both clusters.
"""

import os
import stat
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "create-cluster-issuer.sh"

FAKE_KUBECTL = """#!/usr/bin/env bash
echo "$*" >> "$KUBECTL_LOG"
if [[ "$1" == get && "$2" == clusterissuer ]]; then printf '%s' "${LIVE_ACME_SERVER:-}"; exit 0; fi
if [[ "$1" == apply ]]; then cat >> "$KUBECTL_APPLIED"; fi
exit 0
"""


def run(*args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=env, check=False)


def fake_env(tmp_path: Path, live_acme: str = "") -> dict:
    kubectl = tmp_path / "kubectl"
    kubectl.write_text(FAKE_KUBECTL)
    kubectl.chmod(kubectl.stat().st_mode | stat.S_IEXEC)
    return {
        **os.environ,
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "KUBECTL_LOG": str(tmp_path / "calls"),
        "KUBECTL_APPLIED": str(tmp_path / "applied"),
        "LIVE_ACME_SERVER": live_acme,
    }


def docs(text: str) -> list[dict]:
    return [d for d in yaml.safe_load_all(text) if d]


def test_aks_gets_the_acme_issuer() -> None:
    result = run("aks", "--print")
    assert result.returncode == 0, result.stderr
    (issuer,) = docs(result.stdout)
    assert issuer["kind"] == "ClusterIssuer"
    assert issuer["metadata"]["name"] == "letsencrypt-prod"
    acme = issuer["spec"]["acme"]
    assert acme["server"] == "https://acme-v02.api.letsencrypt.org/directory"
    assert acme["privateKeySecretRef"] == {"name": "letsencrypt-prod-account-key"}
    assert acme["solvers"] == [{"http01": {"ingress": {"ingressClassName": "nginx"}}}]


def test_k3s_lan_gets_a_local_ca_under_the_same_name() -> None:
    result = run("k3s-lan", "--print")
    assert result.returncode == 0, result.stderr
    ca, issuer = docs(result.stdout)
    assert ca["kind"] == "Certificate"
    assert ca["metadata"] == {"name": "fawkes-local-ca", "namespace": "cert-manager"}
    assert ca["spec"]["isCA"] is True
    assert ca["spec"]["secretName"] == "fawkes-local-ca"
    assert ca["spec"]["issuerRef"] == {"name": "selfsigned-issuer", "kind": "ClusterIssuer"}
    assert issuer["kind"] == "ClusterIssuer"
    assert issuer["metadata"]["name"] == "letsencrypt-prod"
    assert issuer["spec"] == {"ca": {"secretName": "fawkes-local-ca"}}


@pytest.mark.parametrize("args", [(), ("staging",), ("aks", "--apply"), ("aks", "--print", "x")])
def test_refuses_anything_but_aks_or_k3s_lan(args: tuple[str, ...]) -> None:
    result = run(*args)
    assert result.returncode == 2
    assert "Usage" in result.stderr


def test_aks_applies_without_deleting(tmp_path: Path) -> None:
    result = run("aks", env=fake_env(tmp_path, "https://acme-v02.api.letsencrypt.org/directory"))
    assert result.returncode == 0, result.stderr
    calls = (tmp_path / "calls").read_text()
    assert "delete" not in calls
    assert "apply -f -" in calls
    assert docs((tmp_path / "applied").read_text())[0]["spec"]["acme"]


def test_k3s_lan_replaces_a_live_acme_issuer_and_waits_for_the_ca(tmp_path: Path) -> None:
    result = run("k3s-lan", env=fake_env(tmp_path, "https://acme-v02.api.letsencrypt.org/directory"))
    assert result.returncode == 0, result.stderr
    calls = (tmp_path / "calls").read_text().splitlines()
    delete = next(i for i, c in enumerate(calls) if c.startswith("delete clusterissuer letsencrypt-prod"))
    apply = next(i for i, c in enumerate(calls) if c.startswith("apply -f -"))
    assert delete < apply
    assert any(c.startswith("wait --for=condition=Ready certificate/fawkes-local-ca -n cert-manager") for c in calls)


def test_k3s_lan_keeps_an_issuer_that_is_already_the_ca(tmp_path: Path) -> None:
    result = run("k3s-lan", env=fake_env(tmp_path, ""))
    assert result.returncode == 0, result.stderr
    assert "delete" not in (tmp_path / "calls").read_text()
