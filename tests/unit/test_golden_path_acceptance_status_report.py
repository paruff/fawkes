"""Golden path acceptance writes and uploads the status page's suite report (#3417, step 4)."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "golden-path-acceptance-tests.yml"


def _steps() -> list[dict]:
    return yaml.safe_load(WORKFLOW.read_text())["jobs"]["verify-planes"]["steps"]


def _index(steps: list[dict], name: str) -> int:
    return next(i for i, s in enumerate(steps) if s.get("name") == name)


def test_the_run_names_its_kube_context_only() -> None:
    steps = _steps()
    printed = [i for i, s in enumerate(steps) if "kubectl config current-context" in s.get("run", "")]
    assert len(printed) == 1
    assert "view" not in steps[printed[0]]["run"]
    assert _index(steps, "Set up kubeconfig") < printed[0] < _index(steps, "Pipeline plane")


def test_the_suite_report_is_written_from_the_plane_reports_even_after_a_failure() -> None:
    steps = _steps()
    write = _index(steps, "Write the status report")
    assert steps[write]["if"] == "always()"
    run = steps[write]["run"]
    assert "scripts/write-suite-report.py" in run
    assert "--suite golden-path-acceptance" in run
    assert "--environment staging" in run
    assert "--plane-reports reports" in run
    assert _index(steps, "DORA plane") < write < _index(steps, "Fail if any plane failed")


def test_the_report_is_uploaded_even_when_a_plane_failed() -> None:
    steps = _steps()
    upload = next(s for s in steps if str(s.get("with", {}).get("name", "")).startswith("suite-report-"))
    assert upload["if"] == "always()"
    assert upload["with"]["path"] == "reports/suite-*.json"
    assert upload["with"]["name"].startswith("suite-report-golden-path-acceptance-")
    assert _index(steps, "Write the status report") < steps.index(upload) < _index(steps, "Fail if any plane failed")
