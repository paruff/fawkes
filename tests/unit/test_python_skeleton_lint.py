"""A freshly scaffolded python service must pass the pipeline's lint (#2354).

PipelineRun scaffolded-fawkes-path-rf9z5 failed in lint-and-test: `ruff check .` and
`ruff format --check .` flagged the skeleton's own BDD steps. Placeholders are rendered to a fixed name first.
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

SKELETON = Path(__file__).resolve().parents[2] / "templates/python-service/skeleton"


@pytest.mark.skipif(shutil.which("ruff") is None, reason="ruff not installed")
@pytest.mark.parametrize("args", [["check"], ["format", "--check"]], ids=["check", "format"])
def test_skeleton_passes_ruff(args: list[str], tmp_path: Path) -> None:
    # What the pipeline sees: a rendered copy, `ruff <cmd> .` with no ruff config of its own.
    copy = tmp_path / "svc"
    shutil.copytree(SKELETON, copy)
    for p in copy.rglob("*"):
        if p.is_file() and "${{" in p.read_text():
            p.write_text(re.sub(r"\$\{\{[^}]*\}\}", "scaffold-check", p.read_text()))
    result = subprocess.run(
        ["ruff", *args, "--isolated", "--no-cache", "."], cwd=copy, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
