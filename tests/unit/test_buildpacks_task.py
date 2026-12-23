"""The Buildpacks build Task that replaces kaniko in the golden paths (#3116, #2385)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TEKTON = ROOT / "platform/apps/tekton"
TASK = TEKTON / "buildpacks-build-task.yaml"

BUILDER = (
    "docker.io/paketobuildpacks/ubuntu-noble-builder:0.0.252"
    "@sha256:4f9ca6f22dac52d72ef850f9d08766bc83a75dfa9c6a1f62013da255ad663de0"
)
RUN_IMAGE = (
    "docker.io/paketobuildpacks/ubuntu-noble-run:0.0.180"
    "@sha256:4bc556d000053fa3707d1d4a62bfb51ea33c5ee9d7ea61ea25565ec5f265b1da"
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


def test_build_env_reaches_the_buildpacks_as_platform_env_files() -> None:
    # Buildpacks read settings such as BP_CPYTHON_VERSION from <platform>/env/<NAME>; the
    # lifecycle does not read an app's project.toml, so the Pipeline passes them here.
    assert _params()["build-env"]["default"] == ""
    script = _steps()["create"]["script"]
    assert "$(params.build-env)" in script
    assert "/tmp/platform/env" in script
    assert "-platform=/tmp/platform" in script


def test_no_kaniko_reference_left_in_tekton_or_templates() -> None:
    # #3220 done when: "No kaniko reference left in platform/apps/tekton or templates/".
    found = [
        str(path.relative_to(ROOT))
        for base in (TEKTON, ROOT / "templates")
        for path in sorted(base.rglob("*"))
        if path.is_file() and "kaniko" in path.read_bytes().decode("utf-8", "replace").lower()
    ]
    assert found == []
