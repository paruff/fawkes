"""A freshly scaffolded python service must pass the pipeline's lint (#2354).

PipelineRun scaffolded-fawkes-path-rf9z5 failed in lint-and-test: `ruff check .` and
`ruff format --check .` flagged the skeleton's own BDD steps. Files with ${{ }}
placeholders are not valid input before rendering, so they are skipped.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

SKELETON = Path(__file__).resolve().parents[2] / "templates/python-service/skeleton"


@pytest.mark.skipif(shutil.which("ruff") is None, reason="ruff not installed")
@pytest.mark.parametrize("args", [["check"], ["format", "--check"]], ids=["check", "format"])
def test_skeleton_python_passes_ruff(args: list[str], tmp_path: Path) -> None:
    # A copy outside the repo, run with --isolated: the scaffolded repo has no ruff config of its own.
    copy = tmp_path / "svc"
    shutil.copytree(SKELETON, copy)
    plain = [str(p.relative_to(copy)) for p in copy.rglob("*.py") if "${{" not in p.read_text()]
    result = subprocess.run(
        ["ruff", *args, "--isolated", "--no-cache", *plain], cwd=copy, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
