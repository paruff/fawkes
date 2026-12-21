"""CI and the Brewfile install the same Helm major, so a chart that renders locally renders in CI (#2385)."""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def ci_helm_major() -> str:
    workflow = (REPO_ROOT / ".github/workflows/pre-commit.yml").read_text()
    found = re.findall(r"azure/setup-helm@\S+.*\n\s*with:\s*\n\s*version:\s*\"?v(\d+)\.\d+\.\d+\"?", workflow)
    assert len(found) == 1, f"expected one pinned setup-helm step, found {found}"
    return found[0]


def brew_helm_major() -> str:
    found = re.findall(r'^brew "helm(?:@(\d+))?"', (REPO_ROOT / "Brewfile").read_text(), re.MULTILINE)
    assert len(found) == 1, f"expected one helm formula in the Brewfile, found {found}"
    # The unversioned formula tracks the current major.
    return found[0] or "4"


def test_ci_and_brewfile_use_the_same_helm_major() -> None:
    assert ci_helm_major() == brew_helm_major()


def test_ci_uses_helm_4() -> None:
    assert ci_helm_major() == "4", "Helm 3 security fixes end on 2027-02-10"
