"""The golden-path build never reuses a cached layer (#2951, #1808).

A cached OS-package layer keeps CVEs that upstream has already fixed. Every language now
builds with the `buildpacks-build` Task (#3220), whose own test checks that the lifecycle
runs without a cache directory or cache image (tests/unit/test_buildpacks_task.py).
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "platform/apps/tekton/golden-path-pipeline.yaml"


def build_tasks() -> list[dict]:
    """The golden-path tasks that build and push the image."""
    docs = yaml.safe_load_all(PIPELINE.read_text())
    pipeline = next(d for d in docs if d and d["kind"] == "Pipeline")
    return [t for t in pipeline["spec"]["tasks"] if t["name"].startswith("build-with-")]


def test_golden_path_build_does_not_use_the_layer_cache() -> None:
    """The only builder is the cache-free Buildpacks Task, and nothing turns a cache on."""
    assert [t.get("taskRef") for t in build_tasks()] == [{"name": "buildpacks-build"}]
    assert "--cache=true" not in PIPELINE.read_text()
