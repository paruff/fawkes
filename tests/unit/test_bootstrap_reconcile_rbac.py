"""Regression tests for the bootstrap reconcile CronJob identity (audit 2026-12-18)."""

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
