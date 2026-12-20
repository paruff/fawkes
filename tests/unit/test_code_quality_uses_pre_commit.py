"""CI formats and lints shell and Python through the pre-commit hooks (#2753).

One definition per tool: the version and flags pinned in .pre-commit-config.yaml. code-quality.yml
ran `ruff check .` and `ruff format --check .` with the requirements-dev.txt ruff instead.
"""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/code-quality.yml"


def _steps(job: str) -> dict[str, str]:
    jobs = yaml.safe_load(WORKFLOW.read_text())["jobs"]
    return {s["name"]: s.get("run", "") for s in jobs[job]["steps"]}


def test_python_lint_runs_the_ruff_hooks() -> None:
    steps = _steps("python-lint-and-test")
    assert steps["Ruff check"].startswith("pre-commit run ruff --all-files")
    assert steps["Ruff format check"].startswith("pre-commit run ruff-format --all-files")


def test_shell_formatting_runs_the_shfmt_hook() -> None:
    assert _steps("shell-quality")["Check shell script formatting with shfmt"].startswith(
        "pre-commit run shfmt --all-files"
    )


def test_no_tool_is_run_or_installed_outside_its_hook() -> None:
    text = WORKFLOW.read_text()
    assert "shfmt@" not in text
    assert "run: ruff " not in text
