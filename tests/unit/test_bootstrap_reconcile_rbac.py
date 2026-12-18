"""Regression tests for the bootstrap reconcile CronJob identity (audit 2026-12-18)."""

import os
import subprocess
from pathlib import Path

import yaml


def _docs() -> list[dict]:
    return [d for d in yaml.safe_load_all(Path("platform/bootstrap/reconcile-bootstrap-job.yaml").read_text()) if d]


def test_reconcile_job_uses_dedicated_sa() -> None:
    cron = next(d for d in _docs() if d["kind"] == "CronJob")
    pod = cron["spec"]["jobTemplate"]["spec"]["template"]["spec"]
    assert pod["serviceAccountName"] == "reconcile-bootstrap", "must not borrow the application controller"
    env_names = {e["name"] for e in pod["containers"][0].get("env", [])}
    assert "KUBECONFIG" not in env_names, "must use in-cluster auth, not a mounted controller kubeconfig"
    assert not pod.get("volumes"), "must not mount a controller kubeconfig"


def test_reconcile_role_is_read_only() -> None:
    docs = _docs()
    role = next(d for d in docs if d["kind"] == "Role")
    verbs = {v for r in role["rules"] for v in r["verbs"]}
    resources = {res for r in role["rules"] for res in r["resources"]}
    assert verbs <= {"get", "list", "watch"}
    assert resources <= {"applications", "applicationsets"}
    binding = next(d for d in docs if d["kind"] == "RoleBinding")
    assert binding["subjects"][0]["name"] == "reconcile-bootstrap"
    assert any(d["kind"] == "ServiceAccount" and d["metadata"]["name"] == "reconcile-bootstrap" for d in docs)


def _job_script() -> str:
    cron = next(d for d in _docs() if d["kind"] == "CronJob")
    container = cron["spec"]["jobTemplate"]["spec"]["template"]["spec"]["containers"][0]
    return container["command"][-1]


def _run_job_with_kubectl(tmp_path: Path, kubectl_body: str) -> subprocess.CompletedProcess[str]:
    stub = tmp_path / "kubectl"
    stub.write_text(f"#!/bin/sh\n{kubectl_body}\n")
    stub.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"}
    return subprocess.run(
        ["bash", "-c", _job_script()], env=env, capture_output=True, text=True, timeout=60, check=False
    )


def test_reconcile_job_fails_loudly_when_the_app_list_is_denied(tmp_path: Path) -> None:
    """A forbidden list must not read as 'no drift': the dedicated Role is the detector's only authority (review M2)."""
    proc = _run_job_with_kubectl(
        tmp_path,
        'case "$*" in *"get applications"*) echo "Error from server (Forbidden)" >&2; exit 1;; *) exit 0;; esac',
    )
    assert proc.returncode != 0, "the job silently passed with a denied list"
    assert "Cannot list bootstrap Applications" in proc.stdout + proc.stderr


def test_reconcile_job_still_passes_on_an_empty_authorized_list(tmp_path: Path) -> None:
    """A fresh cluster with no bootstrap Applications yet is legitimate - keep the empty-list semantics."""
    proc = _run_job_with_kubectl(tmp_path, 'case "$*" in *"get applications"*) exit 0;; *) exit 0;; esac')
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "no drift detected" in proc.stdout
