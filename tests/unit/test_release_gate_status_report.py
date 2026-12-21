"""The LAN release gate writes and uploads the status page's suite report (#3417, step 4)."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "release-gate-lan.yml"
JUNIT = "reports/release-gate-lan-junit.xml"


def _steps() -> list[dict]:
    jobs = yaml.safe_load(WORKFLOW.read_text())["jobs"]
    return next(iter(jobs.values()))["steps"]


def _index(name: str) -> int:
    return next(i for i, s in enumerate(_steps()) if s.get("name") == name)


def test_the_gate_keeps_junit_and_its_exit_code() -> None:
    step = _steps()[_index("Run the release gate")]
    assert step["id"] == "gate"
    assert step["env"]["PYTEST_ADDOPTS"] == f"--junitxml={JUNIT}"
    assert "./scripts/test-live-lan.sh" in step["run"]
    assert 'echo "rc=$rc" >> "$GITHUB_OUTPUT"' in step["run"]
    assert 'exit "$rc"' in step["run"]


def test_the_report_is_written_after_the_gate_even_when_it_fails() -> None:
    step = _steps()[_index("Write the status report")]
    assert step["if"] == "always()"
    run = step["run"]
    assert "scripts/write-suite-report.py" in run
    assert "--suite release-gate-lan" in run
    assert "--environment dev" in run  # k3s-lan is the dev environment (owner, 2026-12-21)
    assert f"--junit {JUNIT}" in run
    assert "--pytest-exit" in run
    assert step["env"]["PYTEST_EXIT"] == "${{ steps.gate.outputs.rc }}"
    assert _index("Write the status report") > _index("Run the release gate")


def test_the_report_is_uploaded_even_when_the_gate_fails() -> None:
    steps = _steps()
    upload = next(s for s in steps if str(s.get("uses", "")).startswith("actions/upload-artifact@"))
    assert upload["if"] == "always()"
    assert upload["with"]["path"] == "reports/suite-*.json"
    assert upload["with"]["name"].startswith("suite-report-release-gate-lan-")
    assert steps.index(upload) > _index("Write the status report")


def test_the_run_names_its_kube_context_only() -> None:
    printed = [s for s in _steps() if "kubectl config current-context" in s.get("run", "")]
    assert len(printed) == 1
    assert "view" not in printed[0]["run"]
