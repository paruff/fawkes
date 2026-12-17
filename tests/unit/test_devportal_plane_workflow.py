"""The devportal plane needs --repo, so the verification workflow runs it in its own step (#2354)."""

from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "golden-path-verification.yml"


def test_loop_skips_devportal_script() -> None:
    case = WORKFLOW.read_text().split('case "$script" in', 1)[1].split("esac", 1)[0]
    assert "validate-golden-path-devportal.sh" in case and "continue" in case


def test_devportal_script_runs_with_scaffolded_repo() -> None:
    text = WORKFLOW.read_text()
    assert "scripts/validate-golden-path-devportal.sh --repo" in text
    assert "vars.DEVPORTAL_SCAFFOLD_REPO" in text


def test_an_unset_scaffold_repo_is_reported_not_failed() -> None:
    """Until a scaffolded repo exists the Beta plane is named in the run, not run (#2908)."""
    text = WORKFLOW.read_text()
    branch = text.split('if [ -z "${SCAFFOLD_REPO:-}" ]; then', 1)[1].split("else", 1)[0]
    assert "::warning::" in branch and "::error::" not in branch
    assert "GITHUB_STEP_SUMMARY" in branch and "#2354" in branch
    assert "rc=1" not in branch


def test_devportal_step_passes_the_backstage_token() -> None:
    """Backstage answers 401 to anonymous catalog calls, so the step must hand the script a token (#2354)."""
    text = WORKFLOW.read_text()
    step = text.split("Devportal plane (", 1)[1].split("- name: Upload reports", 1)[0]
    assert "BACKSTAGE_TOKEN: ${{ secrets.BACKSTAGE_TOKEN }}" in step
