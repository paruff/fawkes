"""The merge gate fails when any other check on the pull request's commit fails (#3667)."""

import importlib.util
import subprocess
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/merge-gate.py"
WORKFLOW = ROOT / ".github/workflows/merge-gate.yml"
QUALITY = ROOT / ".github/workflows/code-quality.yml"
SELF = 999

Snapshot = tuple[list[dict[str, Any]], list[dict[str, Any]]]


@pytest.fixture(name="gate")
def _gate() -> ModuleType:
    assert SCRIPT.exists(), "scripts/merge-gate.py is missing"
    spec = importlib.util.spec_from_file_location("merge_gate", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(name: str, conclusion: str | None = "success", **over: Any) -> dict[str, Any]:
    return {
        "id": 1,
        "workflow_id": name,
        "name": name,
        "path": f".github/workflows/{name}.yml",
        "event": "pull_request",
        "status": "completed" if conclusion else "in_progress",
        "conclusion": conclusion,
        "run_number": 1,
        "html_url": f"https://example.test/{name}",
        **over,
    }


def scan(conclusion: str | None, app: str = "github-advanced-security") -> dict[str, Any]:
    status = "completed" if conclusion else "in_progress"
    return {"name": "CodeQL", "app": {"slug": app}, "status": status, "conclusion": conclusion, "html_url": "u"}


def wait(gate: ModuleType, *snapshots: Snapshot | Exception, limit: float = 100) -> int:
    """Run the gate against successive API answers; the last one repeats. Time only moves when it sleeps."""
    left = list(snapshots)
    now = [0.0]

    def fetch() -> Snapshot:
        got = left.pop(0) if len(left) > 1 else left[0]
        if isinstance(got, Exception):
            raise got
        return got

    def sleep(seconds: float) -> None:
        now[0] += seconds

    clock: Callable[[], float] = lambda: now[0]
    result: int = gate.wait_for_checks(fetch, SELF, limit=limit, interval=10, sleep=sleep, clock=clock)
    return result


def test_all_green_passes(gate: ModuleType) -> None:
    assert wait(gate, ([run("a"), run("b", "skipped"), run("c", "neutral")], [])) == 0


@pytest.mark.parametrize("bad", ["failure", "cancelled", "timed_out", "startup_failure", "action_required"])
def test_any_other_conclusion_fails(gate: ModuleType, bad: str) -> None:
    assert wait(gate, ([run("a"), run("b", bad)], [])) == 1


def test_waits_for_a_running_check_and_then_fails_with_it(gate: ModuleType) -> None:
    assert wait(gate, ([run("a", None)], []), ([run("a", "failure")], [])) == 1


def test_a_run_that_appears_late_is_still_seen(gate: ModuleType) -> None:
    assert wait(gate, ([run("a")], []), ([run("a"), run("late", "failure")], [])) == 1


def test_a_check_that_never_finishes_fails(gate: ModuleType) -> None:
    assert wait(gate, ([run("a", None)], [])) == 1


def test_no_other_runs_is_not_a_pass(gate: ModuleType) -> None:
    assert wait(gate, ([run("merge-gate", None, id=SELF)], [])) == 1


def test_an_api_error_is_retried_and_never_passes_by_itself(gate: ModuleType) -> None:
    error = subprocess.CalledProcessError(1, "gh", stderr="502")
    assert wait(gate, error, ([run("a")], [])) == 0
    assert wait(gate, error) == 1


def test_only_the_newest_run_of_a_workflow_counts(gate: ModuleType) -> None:
    """Adding large-pr-approved starts a second PR Size Gate run that replaces the red one."""
    old, new = run("size", "failure"), run("size", "success", id=2, run_number=2)
    assert wait(gate, ([new, old], [])) == 0


def test_the_owner_review_hold_is_not_a_failed_check(gate: ModuleType) -> None:
    assert wait(gate, ([run("a"), run("review-tier", "failure")], [])) == 0


def test_older_merge_gate_runs_do_not_count(gate: ModuleType) -> None:
    mine = run("merge-gate", None, id=SELF, run_number=2)
    assert wait(gate, ([run("a"), mine, run("merge-gate", "cancelled")], [])) == 0


def test_push_runs_of_the_same_commit_do_not_count(gate: ModuleType) -> None:
    assert wait(gate, ([run("a"), run("b", "failure", event="push")], [])) == 0


def test_code_scanning_counts(gate: ModuleType) -> None:
    codeql = run("codeql", "failure", event="dynamic", path="dynamic/github-code-scanning/codeql")
    assert wait(gate, ([run("a"), codeql], [])) == 1
    assert wait(gate, ([run("a")], [scan("failure")])) == 1
    assert wait(gate, ([run("a")], [scan(None)]), ([run("a")], [scan("neutral")])) == 0


def test_actions_check_runs_are_judged_through_their_workflow_run(gate: ModuleType) -> None:
    assert wait(gate, ([run("a")], [scan("failure", app="github-actions")])) == 0


def test_the_workflow_reports_on_every_pull_request() -> None:
    assert WORKFLOW.exists(), "merge-gate.yml is missing"
    workflow = yaml.safe_load(WORKFLOW.read_text())
    trigger = workflow[True]["pull_request"]  # PyYAML reads the bare key `on` as True
    assert not {"branches", "paths", "paths-ignore"} & set(trigger)
    (job,) = workflow["jobs"].values()
    assert job["name"] == "Merge gate"
    assert "if" not in job
    assert set(workflow["permissions"].values()) == {"read"}


def _quality_summary() -> dict[str, Any]:
    jobs: dict[str, Any] = yaml.safe_load(QUALITY.read_text())["jobs"]
    assert set(jobs["quality-summary"]["needs"]) == set(jobs) - {"quality-summary"}, "a job is left out"
    summary: dict[str, Any] = jobs["quality-summary"]
    return summary


def test_quality_summary_covers_every_job() -> None:
    _quality_summary()


@pytest.mark.parametrize(
    ("results", "code"),
    [("success skipped", 0), ("success failure skipped", 1), ("cancelled success", 1)],
)
def test_quality_summary_fails_with_its_jobs(results: str, code: int) -> None:
    steps = _quality_summary()["steps"]
    step = next((s for s in steps if s.get("name") == "Fail if any check failed"), None)
    assert step, "Quality Summary has no failing step"
    assert step["env"]["RESULTS"] == "${{ join(needs.*.result, ' ') }}"
    env = {"PATH": "/usr/bin:/bin", "RESULTS": results}
    assert subprocess.run(["bash", "-c", step["run"]], env=env, check=False).returncode == code
