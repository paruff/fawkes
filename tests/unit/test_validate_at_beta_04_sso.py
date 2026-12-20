"""scripts/validate-at-beta-04-sso.sh against stub kubectl/curl shaped like fawkes-dev-aks (#3052, AC-BETA-04)."""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/validate-at-beta-04-sso.sh"

DEX = """connectors:
  - type: github
    id: github
    config:
      orgs:
        - name: uFawkes
          teams: [developers, approvers]
"""
# The live argocd-rbac-cm policy.csv on 2026-12-19.
POLICY = """g, uFawkes:developers, role:developer
g, uFawkes:approvers, role:approver
p, role:developer, applications, get, */*, allow
p, role:developer, applications, sync, golden-paths/*, allow
p, role:developer, applications, sync, golden-paths-staging/*, allow
g, role:approver, role:developer
p, role:approver, applications, sync, */*, allow
p, role:approver, applications, sync, golden-paths-prod/*, allow
"""

KUBECTL = r"""#!/usr/bin/env bash
a="$*"
case "$a" in
  *cluster-info*) exit 0 ;;
  *"get deployment"*dex*) exit 0 ;;
  *argocd-cm*admin*) echo false ;;
  *argocd-cm*) cat "$FX/dex.config" ;;
  *argocd-rbac-cm*) cat "$FX/policy.csv" ;;
  *"get ingress -n argocd"*) echo "argocd.example" ;;
  *"get ingress -n monitoring"*) echo "grafana.example" ;;
  *"get ingress -n fawkes"*) echo "github-push-listener-tls hooks.example" ;;
  *"get configmap -n monitoring"*) echo "[auth.github]" ;;
  *"get configmap -n fawkes"*) printf 'auth:\n  providers:\n    github: {}\n' ;;
esac
exit 0
"""
# Argo CD redirects to sign-in with 303; Dex answers 400 to a callback without state.
CURL = r"""#!/usr/bin/env bash
case "$*" in
  *argocd.example/auth/login*) echo 303 ;;
  *argocd.example/api/dex/callback*) echo 400 ;;
  *grafana.example/login*) echo 200 ;;
  *) echo 000 ;;
esac
"""


def run(tmp_path: Path, dex: str = DEX, policy: str = POLICY) -> subprocess.CompletedProcess[str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in (("kubectl", KUBECTL), ("curl", CURL)):
        p = bin_dir / name
        p.write_text(body)
        p.chmod(p.stat().st_mode | stat.S_IEXEC)
    fx = tmp_path / "fx"
    fx.mkdir()
    (fx / "dex.config").write_text(dex)
    (fx / "policy.csv").write_text(policy)
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "FX": str(fx)}
    return subprocess.run(
        ["bash", str(SCRIPT), "-r", str(tmp_path / "report.json")],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env=env,
        check=False,
    )


@pytest.mark.skipif(shutil.which("jq") is None, reason="jq missing")
def test_the_live_aks_setup_passes(tmp_path: Path) -> None:
    r = run(tmp_path)
    assert r.returncode == 0, r.stdout[-2500:]


def test_a_cluster_without_the_github_connector_fails(tmp_path: Path) -> None:
    r = run(tmp_path, dex="connectors: []\n")
    assert r.returncode == 1
    assert "[\u2717]\x1b[0m ArgoCD GitHub Connector" in r.stdout


def test_developers_who_can_sync_everything_fail_the_prod_gate(tmp_path: Path) -> None:
    bad = POLICY + "p, role:developer, applications, sync, */*, allow\n"
    r = run(tmp_path, policy=bad)
    assert r.returncode == 1
    assert "[\u2717]\x1b[0m ArgoCD Production Gate" in r.stdout
