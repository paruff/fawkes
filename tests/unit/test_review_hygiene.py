"""Tests for the review instructions and PR template (#3183, batch 6).

REVIEW.md tells reviewers to skip what pre-commit enforces. The Copilot instructions must
not ask for it again, and the PR template must give the owner Testing, Risk and
How to revert.
"""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
INSTR = (ROOT / ".github/instructions/code-review.instructions.md").read_text()
TEMPLATE = (ROOT / ".github/PULL_REQUEST_TEMPLATE.md").read_text()


@pytest.mark.parametrize(
    "style_check",
    [
        "longer than 50 lines",
        "Docstrings on all",
        "TODO/FIXME/HACK",
        "Type hints present",
        "[SUGGESTION]",
        "Formatting (tabs",
        "Personal style",
    ],
)
def test_instructions_drop_style_level_checks(style_check: str) -> None:
    assert style_check not in INSTR


def test_instructions_point_at_review_md_and_cap_minors() -> None:
    assert "REVIEW.md" in INSTR
    assert "three" in INSTR.lower()


@pytest.mark.parametrize("heading", ["## Testing", "## Risk", "## How to revert"])
def test_template_asks_for_testing_risk_and_revert(heading: str) -> None:
    assert heading in TEMPLATE
