"""`make pre-commit-setup` works on a fresh Mac and installs the pinned pre-commit.

macOS has no `pip` command (only the system Python's `pip3`), so a bare `pip install`
fails with "pip: No such file or directory". The version must be the one pinned in
requirements-dev.txt (ADR-034), not whatever is newest.
"""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
MAKEFILES = [ROOT / "Makefile", ROOT / ".gitops-templates" / "Makefile"]


def pinned_version() -> str:
    match = re.search(r"^pre-commit==(\S+)$", (ROOT / "requirements-dev.txt").read_text(), re.MULTILINE)
    assert match, "requirements-dev.txt must pin pre-commit with =="
    return match.group(1)


def dry_run(makefile: Path) -> str:
    result = subprocess.run(
        ["make", "-n", "-f", str(makefile), "pre-commit-setup"],
        cwd=makefile.parent,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"make -n failed for {makefile}: {result.stderr}"
    return result.stdout


@pytest.mark.parametrize("makefile", MAKEFILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_no_bare_pip(makefile: Path) -> None:
    commands = dry_run(makefile)
    assert not re.search(r"(^|[;&|]\s*)pip3? install", commands, re.MULTILINE), (
        f"{makefile.relative_to(ROOT)} runs a bare pip; macOS has none:\n{commands}"
    )


@pytest.mark.parametrize("makefile", MAKEFILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_installs_the_pinned_version(makefile: Path) -> None:
    commands = dry_run(makefile)
    assert f"pre-commit=={pinned_version()}" in commands, (
        f"{makefile.relative_to(ROOT)} must install pre-commit=={pinned_version()}:\n{commands}"
    )


@pytest.mark.parametrize("makefile", MAKEFILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_prefers_uv_with_python_3_14(makefile: Path) -> None:
    assert "uv tool install --python 3.14" in dry_run(makefile)
