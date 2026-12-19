"""The Python and Node.js golden paths build with Buildpacks; Java stays on kaniko for now (#3220).

Scan, sign and promote take the digest from one task, `build-and-push`, whichever
builder ran. A task that reads a result of a skipped task is skipped too, so the two
builders write the digest to the source workspace and `build-and-push` reads it back.
"""

from pathlib import Path

import yaml

TEKTON = Path(__file__).resolve().parents[2] / "platform/apps/tekton"
DIGEST_FILE = ".fawkes-image-digest"
GATES = {"lint-and-test", "lint-and-test-java", "lint-and-test-nodejs", "sonar-scan", "secrets-scan"}


def tasks() -> dict[str, dict]:
    docs = yaml.safe_load_all((TEKTON / "golden-path-pipeline.yaml").read_text())
    pipeline = next(d for d in docs if d and d["kind"] == "Pipeline")
    return {t["name"]: t for t in pipeline["spec"]["tasks"]}


def languages(task: dict) -> list[str]:
    (when,) = task["when"]
    assert when["input"] == "$(params.language)" and when["operator"] == "in"
    return when["values"]


def test_python_and_nodejs_build_with_the_buildpacks_task() -> None:
    build = tasks()["build-with-buildpacks"]
    assert build["taskRef"] == {"name": "buildpacks-build"}
    assert languages(build) == ["python", "nodejs"]
    params = {p["name"]: p["value"] for p in build["params"]}
    assert params["image"] == "$(params.image-name):$(tasks.fetch-source.results.short-sha)"
    assert params["digest-file"] == DIGEST_FILE


def test_only_java_still_builds_with_kaniko() -> None:
    build = tasks()["build-with-kaniko"]
    assert languages(build) == ["java"]
    (step,) = build["taskSpec"]["steps"]
    assert step["image"].startswith("gcr.io/kaniko-project/executor:")
    assert f"--digest-file=$(workspaces.source.path)/{DIGEST_FILE}" in step["args"]


def test_both_builders_wait_for_every_gate() -> None:
    for name in ("build-with-buildpacks", "build-with-kaniko"):
        assert GATES <= set(tasks()[name]["runAfter"]), name


def test_build_and_push_hands_on_the_digest_whichever_builder_ran() -> None:
    join = tasks()["build-and-push"]
    assert {"build-with-buildpacks", "build-with-kaniko"} <= set(join["runAfter"])
    assert "when" not in join
    spec = join["taskSpec"]
    assert [r["name"] for r in spec["results"]] == ["digest"]
    (step,) = spec["steps"]
    assert f"$(workspaces.source.path)/{DIGEST_FILE}" in step["script"]
    assert "sha256:[0-9a-f]{64}" in step["script"]
    assert "$(results.digest.path)" in step["script"]


def test_python_builds_on_python_3_13_like_the_old_dockerfile() -> None:
    # Paketo's default is 3.11; the Dockerfile image ran python:3.13 (#3220).
    params = {p["name"]: p["value"] for p in tasks()["build-with-buildpacks"]["params"]}
    assert "BP_CPYTHON_VERSION=3.13.*" in params["build-env"].split()


def test_nodejs_builds_on_node_24_like_the_old_dockerfile() -> None:
    # The Dockerfile image ran node:24; pin the same major (#3220).
    params = {p["name"]: p["value"] for p in tasks()["build-with-buildpacks"]["params"]}
    assert "BP_NODE_VERSION=24.*" in params["build-env"].split()


def test_images_leave_out_the_runtime_certificate_helper() -> None:
    # The helper only loads CA certificates from runtime bindings, which no golden path
    # mounts, and its Go 1.27.4 binary carried 6 high findings (#3220).
    params = {p["name"]: p["value"] for p in tasks()["build-with-buildpacks"]["params"]}
    assert "BP_RUNTIME_CERT_BINDING_DISABLED=true" in params["build-env"].split()
