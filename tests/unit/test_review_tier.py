"""Tests for scripts/review-tier.py (#3183, batch 2).

The script maps changed paths to a review tier from REVIEW.md ("Risk sets the depth").
The highest tier of any path wins. An unknown path is Medium, never Low.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/review-tier.py"
_spec = importlib.util.spec_from_file_location("review_tier", SCRIPT)
assert _spec and _spec.loader
tier = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tier)


@pytest.mark.parametrize(
    "path",
    [
        "infra/azure/main.tf",
        ".github/workflows/ci.yml",
        ".github/CODEOWNERS",
        "AGENTS.md",
        "platform/apps/openbao/values.yaml",
        "platform/apps/openbao-secrets/externalsecret.yaml",
        "platform/apps/external-secrets/values.yaml",
        "platform/apps/sealed-secrets/kustomization.yaml",
        "platform/apps/kyverno/values.yaml",
        "platform/policies/require-limits.yaml",
        "platform/apps/argocd/appproject.yaml",
        "platform/apps/postgresql-application.yaml",
        "platform/apps/tekton/rbac.yaml",
        "platform/apps/tekton/clusterrolebinding.yaml",
        "platform/apps/postgresql/secrets/db-sealed.yaml",
    ],
)
def test_high_tier_paths(path: str) -> None:
    assert tier.tier_of([("M", path)]) == "high"


@pytest.mark.parametrize(
    "path",
    [
        "services/devex/app/main.py",
        "scripts/foo.sh",
        "templates/a/b.yaml",
        "charts/x/values.yaml",
        "platform/apps/grafana/values.yaml",
        "README.md.bak",
        "somewhere/unknown.txt",
    ],
)
def test_medium_tier_paths(path: str) -> None:
    assert tier.tier_of([("M", path)]) == "medium"


@pytest.mark.parametrize(
    "change",
    [("M", "docs/a.md"), ("A", "tests/unit/test_x.py"), ("M", "design-system/stories/a.stories.tsx")],
)
def test_low_tier_changes(change: tuple[str, str]) -> None:
    assert tier.tier_of([change]) == "low"


def test_modified_test_is_not_low() -> None:
    assert tier.tier_of([("M", "tests/unit/test_x.py")]) == "medium"


def test_highest_tier_wins() -> None:
    changes = [("M", "docs/a.md"), ("M", "services/a.py"), ("M", "infra/a.tf")]
    assert tier.tier_of(changes) == "high"


def test_empty_diff_is_low() -> None:
    assert tier.tier_of([]) == "low"


def test_parse_name_status_and_plain_paths() -> None:
    text = "A\ttests/unit/test_x.py\nM\tdocs/a.md\nR100\told.md\tdocs/new.md\nservices/b.py\n"
    assert tier.parse_changes(text) == [
        ("A", "tests/unit/test_x.py"),
        ("M", "docs/a.md"),
        ("R", "docs/new.md"),
        ("M", "services/b.py"),
    ]


def test_cli_prints_tier_from_stdin() -> None:
    out = subprocess.run(
        [sys.executable, str(SCRIPT)],
        input="M\t.github/workflows/x.yml\n",
        capture_output=True,
        text=True,
        check=True,
    )
    assert out.stdout.strip() == "high"


def test_codeowners_lists_every_high_tier_path_for_the_owner() -> None:
    lines = [
        ln.split()
        for ln in (ROOT / ".github/CODEOWNERS").read_text().splitlines()
        if ln.strip() and not ln.startswith("#")
    ]
    owned = {parts[0] for parts in lines if parts[1:] == ["@paruff"]}
    missing = [p for p in tier.CODEOWNERS_HIGH_PATHS if p not in owned]
    assert not missing, f"CODEOWNERS lacks an @paruff line for: {missing}"
