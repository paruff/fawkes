"""One Ruff version everywhere (#2352).

Four sites installed Ruff at different versions (hook 0.17.2, requirements-dev 0.17.6,
CI and the Tekton lint step unpinned), so the same file could be fine under one and
rewritten under another. requirements-dev.txt is the source of truth; every other site
must match it.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _find(path: str, pattern: str) -> list[str]:
    return re.findall(pattern, (ROOT / path).read_text())


def test_every_ruff_install_uses_the_version_in_requirements_dev() -> None:
    (expected,) = _find("requirements-dev.txt", r"^ruff==([\d.]+)\s*$".replace("^", "(?m)^"))
    found = {
        ".pre-commit-config.yaml": _find(".pre-commit-config.yaml", r"ruff-pre-commit\n\s+rev: v([\d.]+)"),
        ".github/workflows/reusable-python-service-golden-path.yml": _find(
            ".github/workflows/reusable-python-service-golden-path.yml", r"pip install ruff==([\d.]+)"
        ),
        "platform/apps/tekton/golden-path-pipeline.yaml": _find(
            "platform/apps/tekton/golden-path-pipeline.yaml", r"pip install --no-cache-dir --quiet ruff==([\d.]+)"
        ),
    }
    wrong = {site: versions for site, versions in found.items() if versions != [expected]}
    assert not wrong, f"expected ruff=={expected} at every site, got: {wrong}"
