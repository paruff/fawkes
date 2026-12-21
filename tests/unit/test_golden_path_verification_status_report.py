"""Golden path verification writes and uploads the status page's suite report (#3417, step 4)."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "golden-path-verification.yml"


def _jobs() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())["jobs"]


def _index(steps: list[dict], name: str) -> int:
    return next(i for i, s in enumerate(steps) if s.get("name") == name)


def test_each_leg_names_its_kube_context_only() -> None:
    steps = _jobs()["verify"]["steps"]
    printed = [i for i, s in enumerate(steps) if "kubectl config current-context" in s.get("run", "")]
    assert len(printed) == 1
    assert "view" not in steps[printed[0]]["run"]
    assert printed[0] > _index(steps, "Configure kubeconfig")


def test_the_publisher_writes_one_suite_report_from_every_legs_plane_reports() -> None:
    steps = _jobs()["publish"]["steps"]
    write = _index(steps, "Write the status report")
    assert steps[write]["if"] == "always()"
    run = steps[write]["run"]
    assert "scripts/write-suite-report.py" in run
    assert "--suite golden-path-verification" in run
    assert "--environment staging" in run
    assert "--plane-reports reports" in run
    assert _index(steps, "Download every leg's reports") < write < _index(steps, "Generate docs/PLATFORM_STATUS.md")


def test_the_report_is_uploaded_even_when_a_leg_failed() -> None:
    steps = _jobs()["publish"]["steps"]
    upload = next(s for s in steps if str(s.get("with", {}).get("name", "")).startswith("suite-report-"))
    assert upload["if"] == "always()"
    assert upload["with"]["path"] == "reports/suite-*.json"
    assert upload["with"]["name"].startswith("suite-report-golden-path-verification-")
    assert steps.index(upload) > _index(steps, "Write the status report")
