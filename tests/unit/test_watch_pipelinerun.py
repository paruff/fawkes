"""scripts/watch-pipelinerun.sh waits for a PipelineRun and reports it (#2354).

Every wait in the #2354 session was a hand-rolled poll loop; two returned at once because
they backgrounded themselves. One script, tested against a stub kubectl.
"""

import os
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/watch-pipelinerun.sh"

STUB = """#!/usr/bin/env bash
case "$*" in
  *"get pipelinerun"*"conditions[0].status"*) echo "${FAKE_STATUS:-Unknown}" ;;
  *"get pipelinerun"*"conditions[0].reason"*) echo "${FAKE_REASON:-}" ;;
  *"get taskrun"*) printf '%s\\n' "${FAKE_TASKS:-}" ;;
  *logs*) echo "${FAKE_LOG:-}" ;;
esac
"""


def run(tmp_path: Path, *args: str, **env: str) -> subprocess.CompletedProcess:
    kubectl = tmp_path / "kubectl"
    kubectl.write_text(STUB)
    kubectl.chmod(0o755)
    return subprocess.run(
        [str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}", **env},
    )


def test_success_exits_0_and_lists_tasks(tmp_path: Path) -> None:
    r = run(tmp_path, "run-1", FAKE_STATUS="True", FAKE_REASON="Succeeded", FAKE_TASKS="fetch-source Succeeded pod-a")
    assert r.returncode == 0, r.stderr
    assert "Succeeded" in r.stdout and "fetch-source" in r.stdout


def test_failure_exits_1_and_shows_the_failing_log(tmp_path: Path) -> None:
    r = run(
        tmp_path,
        "run-1",
        FAKE_STATUS="False",
        FAKE_REASON="Failed",
        FAKE_TASKS="fetch-source Succeeded pod-a\ngitops-promote StepFailed pod-b",
        FAKE_LOG="remote: Write access to repository not granted.",
    )
    assert r.returncode == 1
    assert "gitops-promote" in r.stdout and "Write access to repository not granted" in r.stdout


def test_times_out_with_exit_3(tmp_path: Path) -> None:
    r = run(tmp_path, "run-1", "--timeout", "1", "--interval", "1", FAKE_STATUS="Unknown")
    assert r.returncode == 3
    assert "timed out" in r.stderr


def test_missing_name_is_a_usage_error(tmp_path: Path) -> None:
    r = run(tmp_path)
    assert r.returncode == 2
    assert "usage" in r.stderr.lower()
