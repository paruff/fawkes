"""The Backstage image, MkDocs for TechDocs included, is built only in uFawkes/fawkes-backstage (#3463)."""

from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github/workflows"


def test_no_workflow_here_publishes_the_backstage_image() -> None:
    """That repo builds, scans and signs it; a second publisher could overwrite a tag unsigned."""
    workflows = sorted(WORKFLOWS.glob("*.y*ml"))
    assert workflows
    assert [w.name for w in workflows if "ghcr.io/paruff/fawkes-backstage" in w.read_text()] == []
