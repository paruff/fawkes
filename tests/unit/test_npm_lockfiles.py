"""A Dockerfile that runs `npm ci` needs a lock file beside it, or it cannot build."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOCKERFILES = [
    path
    for pattern in ("services/**/Dockerfile", "templates/*/skeleton/Dockerfile")
    for path in sorted(ROOT.glob(pattern))
    if "npm ci" in path.read_text()
]


@pytest.mark.parametrize("dockerfile", DOCKERFILES, ids=lambda p: str(p.relative_to(ROOT).parent))
def test_npm_ci_has_a_lock_file(dockerfile: Path) -> None:
    assert (dockerfile.parent / "package-lock.json").is_file()
