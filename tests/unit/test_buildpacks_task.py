"""The Buildpacks build Task that replaces kaniko in the golden paths (#3116, #2385)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TEKTON = ROOT / "platform/apps/tekton"
TASK = TEKTON / "buildpacks-build-task.yaml"

BUILDER = (
    "docker.io/paketobuildpacks/ubuntu-noble-builder:0.0.238"
    "@sha256:c5da00d7630811108a306c3b9aaf0c56164f4a20968a7874fa698ac4632815a0"
)
RUN_IMAGE = (
    "docker.io/paketobuildpacks/ubuntu-noble-run:0.0.169"
    "@sha256:5214b48c849ca542f7b226f680cbbd99cc6831af6fb4323c25249272c0127b53"
)


def _task() -> dict:
    (task,) = [d for d in yaml.safe_load_all(TASK.read_text()) if d]
    return task


def _steps() -> dict[str, dict]:
    return {s["name"]: s for s in _task()["spec"]["steps"]}


def _params() -> dict[str, dict]:
    return {p["name"]: p for p in _task()["spec"]["params"]}


def test_task_is_synced_by_argo_cd() -> None:
    kustomization = yaml.safe_load((TEKTON / "kustomization.yaml").read_text())
    assert "buildpacks-build-task.yaml" in kustomization["resources"]
    assert _task()["kind"] == "Task" and _task()["metadata"]["name"] == "buildpacks-build"


def test_builder_and_run_image_are_pinned_by_digest() -> None:
    # The builder's own default run image is `ubuntu-noble-run:latest`, so the run image is pinned here too.
    assert {s["image"] for s in _task()["spec"]["steps"]} == {BUILDER}
    assert _params()["run-image"]["default"] == RUN_IMAGE


def test_build_runs_as_the_builders_cnb_user_after_a_root_prepare() -> None:
    steps = _steps()
    assert list(steps) == ["prepare", "create"]
    assert steps["prepare"]["securityContext"]["runAsUser"] == 0
    # CNB_USER_ID and CNB_GROUP_ID in the pinned builder's image config are 1001.
    assert steps["create"]["securityContext"] == {"runAsUser": 1001, "runAsGroup": 1001}
    assert '"$CNB_USER_ID:$CNB_GROUP_ID"' in steps["prepare"]["script"]


def test_build_never_reuses_a_layer_cache() -> None:
    # Same rule as the kaniko build (#2951): a cached layer keeps CVEs upstream has already fixed.
    script = _steps()["create"]["script"]
    assert "/cnb/lifecycle/creator" in script
    assert "-cache-dir" not in script and "-cache-image" not in script


def test_digest_result_comes_from_the_lifecycle_report() -> None:
    assert [r["name"] for r in _task()["spec"]["results"]] == ["digest"]
    script = _steps()["create"]["script"]
    assert "-report=/layers/report.toml" in script
    assert "$(results.digest.path)" in script


def test_digest_can_also_go_to_a_file_in_the_source_workspace() -> None:
    # The golden path reads it back there, because a skipped builder emits no result (#3220).
    assert _params()["digest-file"]["default"] == ""
    script = _steps()["create"]["script"]
    assert '"$(workspaces.source.path)/$(params.digest-file)"' in script
