"""scripts/write-suite-report.py turns a suite's JUnit file into the status page's report (#3417, step 3)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "write-suite-report.py"
JUNIT = """<?xml version="1.0"?>
<testsuites><testsuite name="pytest">
  <testcase classname="a" name="ok1"/>
  <testcase classname="a" name="ok2"/>
  <testcase classname="a" name="bad"><failure message="x"/></testcase>
  <testcase classname="a" name="broken"><error message="y"/></testcase>
  <testcase classname="a" name="later"><skipped message="z"/></testcase>
</testsuite></testsuites>
"""


def _write(tmp: Path, junit: str | None, *extra: str) -> tuple[subprocess.CompletedProcess[str], dict | None]:
    xml = tmp / "results.xml"
    if junit is not None:
        xml.write_text(junit)
    out = tmp / "reports"
    args = [
        sys.executable,
        str(SCRIPT),
        "--suite", "lan-smoke-report",
        "--environment", "k3s-lan",
        "--junit", str(xml),
        "--run-url", "https://github.com/paruff/fawkes/actions/runs/1",
        "--started-at", "2026-12-22T05:30:00Z",
        "--finished-at", "2026-12-22T05:41:00Z",
        "--out-dir", str(out),
        *extra,
    ]  # fmt: skip
    run = subprocess.run(args, capture_output=True, text=True, check=False)
    files = sorted(out.glob("suite-lan-smoke-report-k3s-lan-*.json")) if out.is_dir() else []
    return run, (json.loads(files[0].read_text()) if files else None)


def test_counts_and_names_from_junit(tmp_path: Path) -> None:
    run, report = _write(tmp_path, JUNIT)
    assert run.returncode == 0, run.stderr
    assert report == {
        "suite": "lan-smoke-report",
        "environment": "k3s-lan",
        "run_url": "https://github.com/paruff/fawkes/actions/runs/1",
        "started_at": "2026-12-22T05:30:00Z",
        "finished_at": "2026-12-22T05:41:00Z",
        "conclusion": "failure",
        "summary": {"total": 5, "passed": 2, "failed": 2, "skipped": 1},
    }


def test_all_passing_is_success(tmp_path: Path) -> None:
    junit = '<testsuite><testcase name="a"/><testcase name="b"><skipped/></testcase></testsuite>'
    _, report = _write(tmp_path, junit)
    assert report is not None
    assert report["conclusion"] == "success"
    assert report["summary"] == {"total": 2, "passed": 1, "failed": 0, "skipped": 1}


def test_a_missing_junit_file_is_an_error_report(tmp_path: Path) -> None:
    run, report = _write(tmp_path, None)
    assert run.returncode == 0, run.stderr
    assert report is not None
    assert report["conclusion"] == "error"
    assert report["summary"]["total"] == 0


def test_a_run_with_no_tests_is_an_error_report(tmp_path: Path) -> None:
    _, report = _write(tmp_path, "<testsuite/>")
    assert report is not None
    assert report["conclusion"] == "error"


def test_pytest_exit_codes_2_to_5_are_an_error_whatever_the_file_says(tmp_path: Path) -> None:
    _, report = _write(tmp_path, JUNIT, "--pytest-exit", "4")
    assert report is not None
    assert report["conclusion"] == "error"


def test_an_unknown_environment_is_refused(tmp_path: Path) -> None:
    xml = tmp_path / "r.xml"
    xml.write_text(JUNIT)
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "--suite", "s", "--environment", "prod-ish", "--junit", str(xml),
         "--out-dir", str(tmp_path)],
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert run.returncode != 0
    assert "environment" in run.stderr
