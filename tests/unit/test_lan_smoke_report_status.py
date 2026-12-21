"""The nightly LAN smoke report also writes the status page's suite report (#3417, step 4)."""

from __future__ import annotations

import json
import os
import stat
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "test-live-lan-report.sh"
WORKFLOW = ROOT / ".github" / "workflows" / "lan-smoke-report.yml"
JUNIT = """<testsuites><testsuite name="pytest">
<testcase classname="tests.smoke.test_a" name="ok1" file="tests/smoke/test_a.py"/>
<testcase classname="tests.smoke.test_a" name="ok2" file="tests/smoke/test_a.py"/>
<testcase classname="tests.smoke.test_a" name="bad" file="tests/smoke/test_a.py"><failure message="x"/></testcase>
<testcase classname="tests.smoke.test_b" name="later" file="tests/smoke/test_b.py"><skipped message="y"/></testcase>
</testsuite></testsuites>
"""


def _fake(bin_dir: Path, name: str, body: str) -> None:
    path = bin_dir / name
    path.write_text("#!/usr/bin/env bash\n" + body)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def _run(tmp: Path, pytest_exit: int, report_dir: Path | None) -> tuple[subprocess.CompletedProcess[str], list[dict]]:
    bin_dir = tmp / "bin"
    bin_dir.mkdir()
    _fake(bin_dir, "kubectl", "echo 'apiVersion: v1'\n")
    _fake(
        bin_dir,
        "pytest",
        'for a in "$@"; do case "$a" in --junitxml=*) junit="${a#--junitxml=}";; esac; done\n'
        f"cat > \"$junit\" <<'XML'\n{JUNIT}XML\nexit {pytest_exit}\n",
    )
    env = {
        **os.environ,
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "TMPDIR": str(tmp),
        "GITHUB_STEP_SUMMARY": str(tmp / "summary.md"),
        "GITHUB_SERVER_URL": "https://github.com",
        "GITHUB_REPOSITORY": "paruff/fawkes",
        "GITHUB_RUN_ID": "42",
    }
    env.pop("SUITE_REPORT_DIR", None)
    if report_dir is not None:
        env["SUITE_REPORT_DIR"] = str(report_dir)
    run = subprocess.run(
        ["bash", str(SCRIPT)], check=False, cwd=ROOT, env=env, capture_output=True, text=True, timeout=60
    )
    reports = [json.loads(p.read_text()) for p in sorted((report_dir or tmp).glob("suite-*.json"))]
    return run, reports


def test_a_run_with_failures_writes_a_failure_report(tmp_path: Path) -> None:
    run, reports = _run(tmp_path, 1, tmp_path / "reports")
    assert run.returncode == 0, run.stderr
    assert len(reports) == 1
    r = reports[0]
    assert (r["suite"], r["environment"], r["conclusion"]) == ("lan-smoke-report", "k3s-lan", "failure")
    assert r["summary"] == {"total": 4, "passed": 2, "failed": 1, "skipped": 1}
    assert r["run_url"] == "https://github.com/paruff/fawkes/actions/runs/42"


def test_a_run_that_tested_nothing_writes_an_error_report_and_still_fails(tmp_path: Path) -> None:
    run, reports = _run(tmp_path, 3, tmp_path / "reports")
    assert run.returncode == 3
    assert [r["conclusion"] for r in reports] == ["error"]


def test_without_a_report_dir_nothing_is_written(tmp_path: Path) -> None:
    run, reports = _run(tmp_path, 0, None)
    assert run.returncode == 0, run.stderr
    assert reports == []


def _steps() -> list[dict]:
    workflow = yaml.safe_load(WORKFLOW.read_text())
    return workflow["jobs"]["report"]["steps"]


def test_the_workflow_writes_and_uploads_the_report_even_when_the_run_fails() -> None:
    steps = _steps()
    run_step = next(s for s in steps if s.get("run", "").strip() == "./scripts/test-live-lan-report.sh")
    assert run_step["env"]["SUITE_REPORT_DIR"] == "reports"
    upload = next(s for s in steps if str(s.get("uses", "")).startswith("actions/upload-artifact@"))
    assert upload["if"] == "always()"
    assert upload["with"]["path"] == "reports/suite-*.json"
    assert upload["with"]["name"].startswith("suite-report-lan-smoke-report-")
    assert steps.index(upload) > steps.index(run_step)


def test_the_workflow_prints_the_kube_context_name_only() -> None:
    printed = [s for s in _steps() if "kubectl config current-context" in s.get("run", "")]
    assert len(printed) == 1
    assert "view" not in printed[0]["run"]
