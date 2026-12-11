"""Scaffolded service pipelines don't reuse cached OS-package layers either (#2951, #1808)."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKELETONS = sorted(ROOT.glob("templates/*/skeleton/tekton-pipeline.yaml"))


def test_skeletons_were_found() -> None:
    """Guards the glob: the parametrised test below is vacuous without files."""
    assert len(SKELETONS) >= 3


@pytest.mark.parametrize("path", SKELETONS, ids=lambda p: p.parts[-3])
def test_skeleton_build_does_not_use_the_layer_cache(path: Path) -> None:
    """A cached `apt-get upgrade` layer keeps CVEs the mirror has already fixed."""
    assert "--cache=true" not in path.read_text()
