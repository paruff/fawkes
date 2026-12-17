"""The golden-path build never reuses a cached OS-package layer (#2951, #1808)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "platform/apps/tekton/golden-path-pipeline.yaml"


def build_args() -> list[str]:
    """Arguments of the kaniko build step in the golden-path Pipeline."""
    docs = yaml.safe_load_all(PIPELINE.read_text())
    pipeline = next(d for d in docs if d and d["kind"] == "Pipeline")
    task = next(t for t in pipeline["spec"]["tasks"] if t["name"] == "build-with-kaniko")
    return task["taskSpec"]["steps"][0]["args"]


def test_golden_path_build_does_not_use_the_layer_cache() -> None:
    """A cached `apt-get upgrade` layer keeps CVEs the Debian mirror has already fixed."""
    assert "--cache=true" not in build_args()
