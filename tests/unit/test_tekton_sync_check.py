"""A broken Tekton change fails the tekton sync instead of the next real run (#3223).

#3218 gave Tekton a shell image that runs as root, and every TaskRun with a script
failed in `place-scripts` until someone ran a pipeline by hand. The PostSync check
starts one scripted TaskRun after each sync and fails the sync if it does not succeed.
"""

from pathlib import Path

import yaml

TEKTON = Path(__file__).resolve().parents[2] / "platform/apps/tekton"
CHECK = TEKTON / "sync-check.yaml"
IMAGE = "docker.io/alpine/k8s:1.37.4@sha256:cab28545efcaa712d0493994d01040683f625ee4db65aa43c37d8e666a65a887"


def _docs() -> dict[str, dict]:
    return {d["kind"]: d for d in yaml.safe_load_all(CHECK.read_text()) if d}


def _job() -> dict:
    return _docs()["Job"]


def test_check_is_synced_with_tekton() -> None:
    resources = yaml.safe_load((TEKTON / "kustomization.yaml").read_text())["resources"]
    assert "sync-check.yaml" in resources


def test_job_is_a_post_sync_hook_that_fails_once() -> None:
    job = _job()
    annotations = job["metadata"]["annotations"]
    assert annotations["argocd.argoproj.io/hook"] == "PostSync"
    # Keep a failed check around to read; replace it on the next sync.
    assert annotations["argocd.argoproj.io/hook-delete-policy"] == "BeforeHookCreation"
    assert job["spec"]["backoffLimit"] == 0
    assert 0 < job["spec"]["activeDeadlineSeconds"] <= 600


def test_job_runs_as_non_root_with_a_pinned_image() -> None:
    pod = _job()["spec"]["template"]["spec"]
    assert pod["securityContext"]["runAsNonRoot"] is True
    (container,) = pod["containers"]
    assert container["image"] == IMAGE
    assert container["securityContext"]["allowPrivilegeEscalation"] is False
    assert container["securityContext"]["capabilities"]["drop"] == ["ALL"]


def test_check_task_run_uses_a_script_step() -> None:
    """A step with `script:` is what needs Tekton's shell image in `place-scripts`."""
    run = yaml.safe_load(_docs()["ConfigMap"]["data"]["taskrun.yaml"])
    assert run["kind"] == "TaskRun" and run["metadata"]["generateName"]
    (step,) = run["spec"]["taskSpec"]["steps"]
    assert step["script"].startswith("#!/bin/sh")
    assert step["image"] == IMAGE


def test_job_fails_when_the_task_run_fails() -> None:
    script = _job()["spec"]["template"]["spec"]["containers"][0]["args"][-1]
    assert "kubectl create" in script
    assert '"False") ' in script and "exit 1" in script


def test_role_only_touches_task_runs() -> None:
    docs = _docs()
    (rule,) = docs["Role"]["rules"]
    assert rule["apiGroups"] == ["tekton.dev"] and rule["resources"] == ["taskruns"]
    assert set(rule["verbs"]) == {"create", "get", "list", "watch", "delete"}
    assert docs["RoleBinding"]["subjects"][0]["name"] == _job()["spec"]["template"]["spec"]["serviceAccountName"]
