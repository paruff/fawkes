"""The AKS apply stops when a Secret that Dex's config names is missing (#3463).

Argo CD leaves an unresolved `$secret:key` in dex.config as literal text. For a static client that text is then the
client secret, and it is published in this repo.
"""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check-dex-secrets.sh"
VALUES = ROOT / "infra" / "azure-argocd" / "values-aks.yaml"
WORKFLOW = ROOT / ".github" / "workflows" / "terraform-apply.yml"

FAKE_KUBECTL = """#!/bin/bash
echo "$*" >> "$LOG"
case "$*" in *"secret $GONE "*) echo 'Error from server (NotFound): secrets not found' >&2; exit 1 ;; esac
case "$*" in
  *part-of*) [ "$NO_LABEL" = 1 ] || echo argocd ;;
  *"data['$EMPTY_KEY']"*) ;;
  *) echo c2VjcmV0LXZhbHVl ;;
esac
"""


def _run(tmp_path: Path, **env: str) -> tuple[subprocess.CompletedProcess[str], str]:
    fake = tmp_path / "kubectl"
    fake.write_text(FAKE_KUBECTL)
    fake.chmod(0o755)
    log = tmp_path / "log"
    base = {"GONE": "none", "EMPTY_KEY": "none", "NO_LABEL": "0", "LOG": str(log)}
    full = {**os.environ, **base, **env, "PATH": f"{tmp_path}:{os.environ['PATH']}"}
    proc = subprocess.run(["bash", str(SCRIPT), str(VALUES)], env=full, capture_output=True, text=True, check=False)
    return proc, log.read_text() if log.exists() else ""


def test_passes_when_every_secret_dex_names_is_there(tmp_path: Path) -> None:
    proc, calls = _run(tmp_path)
    assert proc.returncode == 0, proc.stderr
    for name in ("argocd-github-oauth", "argocd-grafana-dex", "argocd-backstage-dex", "argocd-dex-test-users"):
        assert f"secret {name} " in calls
    assert "c2VjcmV0LXZhbHVl" not in proc.stdout + proc.stderr


@pytest.mark.parametrize(
    "env",
    [{"GONE": "argocd-backstage-dex"}, {"EMPTY_KEY": "clientSecret"}, {"NO_LABEL": "1"}],
    ids=["missing secret", "empty key", "label Argo CD needs"],
)
def test_fails_and_names_what_is_missing(tmp_path: Path, env: dict[str, str]) -> None:
    proc, _ = _run(tmp_path, **env)
    assert proc.returncode == 1
    assert "argocd-backstage-dex" in proc.stderr
    assert "c2VjcmV0LXZhbHVl" not in proc.stdout + proc.stderr


def test_a_file_with_no_references_is_an_error_not_a_pass(tmp_path: Path) -> None:
    empty = tmp_path / "values.yaml"
    empty.write_text("dex: {}\n")
    proc = subprocess.run(["bash", str(SCRIPT), str(empty)], capture_output=True, text=True, check=False)
    assert proc.returncode != 0


def test_the_apply_job_checks_before_it_applies() -> None:
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["aks-apply"]["steps"]
    runs = [s.get("run", "") for s in steps]
    check = next(
        i for i, r in enumerate(runs) if "scripts/check-dex-secrets.sh infra/azure-argocd/values-aks.yaml" in r
    )
    assert check < next(i for i, r in enumerate(runs) if "terraform apply" in r)
    assert steps[check]["env"]["KUBECONFIG"] == "${{ env.TF_VAR_kubeconfig_path }}"
