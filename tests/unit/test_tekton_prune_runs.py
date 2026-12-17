"""Old PipelineRuns and their workspace disks don't pile up in fawkes (#3223).

The cluster held about 45 leftover 2Gi PVCs, some 16 days old. Each belongs to a
PipelineRun, so deleting the run deletes its disk. A CronJob keeps the newest
finished runs of each pipeline and deletes the rest.
"""

import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

TEKTON = Path(__file__).resolve().parents[2] / "platform/apps/tekton"
PRUNE = TEKTON / "prune-runs.yaml"
IMAGE = "docker.io/alpine/k8s:1.37.4@sha256:cab28545efcaa712d0493994d01040683f625ee4db65aa43c37d8e666a65a887"


def _docs() -> dict[str, dict]:
    return {d["kind"]: d for d in yaml.safe_load_all(PRUNE.read_text()) if d}


def _pod() -> dict:
    return _docs()["CronJob"]["spec"]["jobTemplate"]["spec"]["template"]["spec"]


def _select(lines: list[str], keep: int = 2) -> list[str]:
    awk = _docs()["ConfigMap"]["data"]["select.awk"]
    out = subprocess.run(
        ["awk", "-v", f"keep={keep}", awk], input="\n".join(lines) + "\n", capture_output=True, text=True, check=True
    )
    return out.stdout.split()


def test_prune_is_synced_with_tekton() -> None:
    resources = yaml.safe_load((TEKTON / "kustomization.yaml").read_text())["resources"]
    assert "prune-runs.yaml" in resources


def test_cron_job_runs_alone_and_keeps_ten() -> None:
    cron = _docs()["CronJob"]
    assert cron["spec"]["concurrencyPolicy"] == "Forbid"
    env = {e["name"]: e["value"] for e in _pod()["containers"][0]["env"]}
    assert env["KEEP"] == "10"


def test_cron_job_runs_as_non_root_with_a_pinned_image() -> None:
    pod = _pod()
    assert pod["securityContext"]["runAsNonRoot"] is True
    (container,) = pod["containers"]
    assert container["image"] == IMAGE
    assert container["securityContext"]["allowPrivilegeEscalation"] is False
    assert container["securityContext"]["readOnlyRootFilesystem"] is True


def test_role_only_reads_and_deletes_pipeline_runs() -> None:
    docs = _docs()
    (rule,) = docs["Role"]["rules"]
    assert rule["apiGroups"] == ["tekton.dev"] and rule["resources"] == ["pipelineruns"]
    assert set(rule["verbs"]) == {"get", "list", "delete"}
    assert docs["RoleBinding"]["subjects"][0]["name"] == _pod()["serviceAccountName"]


@pytest.mark.skipif(not shutil.which("awk"), reason="awk runs the selection")
def test_keeps_the_newest_runs_of_each_pipeline() -> None:
    # generateName, pipeline label, name, completion time; oldest first, as kubectl --sort-by gives them
    lines = [
        "python-fawkes-path- python-fawkes-path-pipeline python-fawkes-path-a 2026-12-01T00:00:00Z",
        "java-fawkes-path- java-fawkes-path-pipeline java-fawkes-path-a 2026-12-02T00:00:00Z",
        "python-fawkes-path- python-fawkes-path-pipeline python-fawkes-path-b 2026-12-03T00:00:00Z",
        "python-fawkes-path- python-fawkes-path-pipeline python-fawkes-path-c 2026-12-04T00:00:00Z",
        "python-fawkes-path- python-fawkes-path-pipeline python-fawkes-path-d 2026-12-05T00:00:00Z",
    ]
    assert _select(lines) == ["python-fawkes-path-b", "python-fawkes-path-a"]


@pytest.mark.skipif(not shutil.which("awk"), reason="awk runs the selection")
def test_never_deletes_a_run_that_is_still_going() -> None:
    # Runs with no generateName fall back to the pipeline label.
    lines = [
        "<none> proof-a proof-a <none>",
        "<none> proof-a proof-b 2026-12-03T00:00:00Z",
        "<none> proof-a proof-c 2026-12-04T00:00:00Z",
    ]
    assert _select(lines, keep=1) == ["proof-b"]
