"""A green golden-path-verification run must mean the planes passed (#1909, #2352).

Until now the job exited 0 with no kubeconfig secret and when every plane failed.
"""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "golden-path-verification.yml"


def _steps() -> dict[str, str]:
    doc = yaml.safe_load(WORKFLOW.read_text())
    return {s.get("name", ""): s.get("run", "") for s in doc["jobs"]["verify"]["steps"]}


def test_missing_kubeconfig_secret_fails_the_job() -> None:
    run = _steps()["Configure kubeconfig"]
    assert "exit 1" in run and "exit 0" not in run


def test_a_failing_plane_fails_the_job_after_reports_publish() -> None:
    steps = _steps()
    names = list(steps)
    assert "exit 0" not in steps["Run each verification plane (independently - one failure must not hide the others)"]
    assert "Fail if any plane failed" in names
    assert names.index("Fail if any plane failed") > names.index(
        "Publish PLATFORM_STATUS.md to the platform-status branch"
    )
