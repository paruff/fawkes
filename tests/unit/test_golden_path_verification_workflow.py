"""A green golden-path-verification run must mean the planes passed (#1909, #2352).

Until now the job exited 0 with no kubeconfig secret and when every plane failed.
It also runs once per golden path (python, java, nodejs), so a Node.js run can be linked as evidence (#2992).
"""

from pathlib import Path
from typing import Any

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "golden-path-verification.yml"
SERVICES = ["python-fawkes-path", "java-fawkes-path", "nodejs-fawkes-path"]
RUN_PLANES = "Run each verification plane (independently - one failure must not hide the others)"


def _doc() -> dict[str, Any]:
    return yaml.safe_load(WORKFLOW.read_text())


def _steps(job: str = "verify") -> dict[str, dict[str, Any]]:
    return {s.get("name", ""): s for s in _doc()["jobs"][job]["steps"]}


def test_missing_kubeconfig_secret_fails_the_job() -> None:
    run = _steps()["Configure kubeconfig"]["run"]
    assert "exit 1" in run and "exit 0" not in run


def test_a_failing_plane_fails_its_leg_after_its_reports_upload() -> None:
    steps = _steps()
    names = list(steps)
    assert "exit 0" not in steps[RUN_PLANES]["run"]
    assert "Fail if any plane failed" in names
    assert names.index("Fail if any plane failed") > names.index("Upload reports as workflow artifact")


def test_matrix_runs_every_golden_path_without_fail_fast() -> None:
    strategy = _doc()["jobs"]["verify"]["strategy"]
    assert strategy["matrix"]["service"] == SERVICES
    assert strategy["fail-fast"] is False


def test_each_leg_checks_its_own_service() -> None:
    steps = _steps()
    assert steps[RUN_PLANES]["env"]["GOLDEN_PATH_SERVICE"] == "${{ matrix.service }}"


def test_each_leg_uploads_its_own_artifact() -> None:
    upload = _steps()["Upload reports as workflow artifact"]
    assert "${{ matrix.service }}" in upload["with"]["name"]
    assert "${{ github.run_id }}" in upload["with"]["name"]


def test_platform_planes_run_once_in_the_python_leg() -> None:
    step = _steps()["Platform planes (once, not per service)"]
    assert step["if"] == "matrix.service == 'python-fawkes-path'"
    assert "validate-golden-path-dora.sh" in step["run"]
    assert "validate-golden-path-progressive-delivery.sh" in step["run"]
    # ... and the per-service loop must not run them a second time.
    assert "validate-golden-path-dora.sh" in _steps()[RUN_PLANES]["run"]  # named only to skip it
    assert "continue" in _steps()[RUN_PLANES]["run"]


def test_publish_waits_for_every_leg_and_fails_if_one_failed() -> None:
    job = _doc()["jobs"]["publish"]
    assert job["needs"] == "verify"
    assert job["if"] == "always()"
    steps = _steps("publish")
    names = list(steps)
    step = steps["Fail if any leg failed"]
    assert step["env"]["VERIFY_RESULT"] == "${{ needs.verify.result }}"
    assert 'test "$VERIFY_RESULT" = success' in step["run"]
    assert names.index("Fail if any leg failed") > names.index("Upload the status report")


def test_no_job_can_write_to_the_repo() -> None:
    """publish-platform-status.yml is the one writer of the platform-status branch (#3417)."""
    doc = _doc()
    assert doc["jobs"]["publish"]["permissions"]["contents"] == "read"
    assert doc["jobs"]["verify"].get("permissions", {}).get("contents", "read") == "read"
