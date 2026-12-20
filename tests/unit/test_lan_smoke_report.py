"""Tests for the nightly LAN smoke report (scripts/test-live-lan-report.sh, lan-smoke-report.yml).

The report runs every tests/smoke file on the LAN k3s so we can see which ones hold there before
they join the release gate. Test failures are the report, so they do not fail the job; a run that
could not test anything (no cluster, no tests collected, pytest crashed) must not look green.
"""

import os
import stat
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "test-live-lan-report.sh"
WORKFLOW = ROOT / ".github" / "workflows" / "lan-smoke-report.yml"

JUNIT = """<?xml version="1.0" encoding="utf-8"?>
<testsuites><testsuite name="pytest" tests="5">
<testcase classname="smoke.test_postgres" name="test_e"/>
<testcase classname="tests.smoke.test_tekton" name="test_a" file="tests/smoke/test_tekton.py"/>
<testcase classname="tests.smoke.test_tekton" name="test_b" file="tests/smoke/test_tekton.py">
<failure message="boom">boom</failure></testcase>
<testcase classname="tests.smoke.test_logging" name="test_c" file="tests/smoke/test_logging.py">
<skipped message="not here"/></testcase>
<testcase classname="tests.smoke.test_logging.TestLoki" name="test_d">
<error message="setup broke">setup broke</error></testcase>
</testsuite></testsuites>
"""


def _fake(bin_dir: Path, name: str, body: str) -> None:
    path = bin_dir / name
    path.write_text("#!/usr/bin/env bash\n" + body)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def _run(tmp_path: Path, pytest_exit: int, write_junit: bool = True) -> subprocess.CompletedProcess[str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    _fake(bin_dir, "kubectl", "echo 'apiVersion: v1'\n")
    junit_write = f"cat > \"$junit\" <<'XML'\n{JUNIT}XML\n" if write_junit else ""
    _fake(
        bin_dir,
        "pytest",
        'for a in "$@"; do case "$a" in --junitxml=*) junit="${a#--junitxml=}";; esac; done\n'
        f"{junit_write}exit {pytest_exit}\n",
    )
    summary = tmp_path / "summary.md"
    env = {
        **os.environ,
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "TMPDIR": str(tmp_path),
        "GITHUB_STEP_SUMMARY": str(summary),
    }
    return subprocess.run(
        ["bash", str(SCRIPT)], check=False, cwd=ROOT, env=env, capture_output=True, text=True, timeout=60
    )


@pytest.mark.parametrize("pytest_exit", [0, 1])
def test_test_results_are_reported_without_failing_the_job(tmp_path: Path, pytest_exit: int) -> None:
    result = _run(tmp_path, pytest_exit)
    assert result.returncode == 0, result.stderr
    summary = (tmp_path / "summary.md").read_text()
    assert "| tests/smoke/test_tekton.py | 1 | 1 | 0 |" in summary
    assert "| tests/smoke/test_logging.py | 0 | 1 | 1 |" in summary, "an error counts as a failure"
    assert "| tests/smoke/test_postgres.py | 1 | 0 | 0 |" in summary, "rootdir tests/ drops the tests. prefix"


@pytest.mark.parametrize("pytest_exit", [2, 3, 4, 5])
def test_a_run_that_tested_nothing_fails(tmp_path: Path, pytest_exit: int) -> None:
    result = _run(tmp_path, pytest_exit)
    assert result.returncode == pytest_exit
    assert f"pytest exited {pytest_exit}" in result.stdout + result.stderr


def test_missing_results_fail(tmp_path: Path) -> None:
    result = _run(tmp_path, 1, write_junit=False)
    assert result.returncode != 0
    assert "no results" in result.stdout + result.stderr


def test_report_runs_every_smoke_file_with_the_lan_required_apps() -> None:
    text = SCRIPT.read_text()
    assert "tests/smoke" in text and "-m smoke" in text
    assert "lan-required-apps.txt" in text


def test_workflow_runs_on_the_lan_runner_only_from_schedule_or_dispatch() -> None:
    doc = yaml.safe_load(WORKFLOW.read_text())
    triggers = set(doc.get("on") or doc[True])  # PyYAML reads the bare key `on` as True
    assert triggers == {"schedule", "workflow_dispatch"}
    job = doc["jobs"]["report"]
    assert job["runs-on"] == ["self-hosted", "fawkes-lan"]
    assert job["timeout-minutes"] <= 30
    assert doc["permissions"] == {"contents": "read"}


def test_workflow_installs_nothing_and_logs_dora_timestamps() -> None:
    text = WORKFLOW.read_text()
    assert not any(w in text for w in ("pip install", "apt-get", "apt install", "dl.k8s.io"))
    assert "job-start:" in text and "job-finish:" in text and "github.sha" in text
    assert "secrets.LAN_K3S_KUBECONFIG" in text
    assert "./scripts/test-live-lan-report.sh" in text
