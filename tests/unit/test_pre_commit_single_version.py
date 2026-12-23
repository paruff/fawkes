"""Every CI install of pre-commit uses the version the repo pins (#3601).

`pip install pre-commit` with no version takes whatever PyPI has that day, so CI and a developer's checkout
(requirements-dev.txt) can run different pre-commit releases.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = [*sorted((ROOT / ".github" / "workflows").glob("*.yml")), ROOT / ".gitops-templates" / "ci.yml"]


def pinned() -> str:
    (version,) = re.findall(r"^pre-commit==([\d.]+)$", (ROOT / "requirements-dev.txt").read_text(), re.MULTILINE)
    return version


def test_every_pre_commit_install_uses_the_pinned_version() -> None:
    installs = [
        (path.relative_to(ROOT), m.group(1))
        for path in FILES
        for m in re.finditer(r"pip install (?:--\S+ )*pre-commit(\S*)", path.read_text())
    ]
    assert installs, "no CI step installs pre-commit"
    wrong = [f"{path}: pre-commit{spec}" for path, spec in installs if spec != f"=={pinned()}"]
    assert not wrong, wrong
