"""The devportal plane needs --repo, so the verification workflow runs it in its own step (#2354)."""

from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "golden-path-verification.yml"


def test_loop_skips_devportal_script() -> None:
    assert "validate-golden-path-devportal.sh) continue" in WORKFLOW.read_text()


def test_devportal_script_runs_with_scaffolded_repo() -> None:
    text = WORKFLOW.read_text()
    assert "scripts/validate-golden-path-devportal.sh --repo" in text
    assert "vars.DEVPORTAL_SCAFFOLD_REPO" in text
