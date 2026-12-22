"""The nightly LAN and acceptance workflows run the preflight first (scripts/preflight.sh, #3420).

Owner's choice, 2026-12-22: the preflight is the first check of each run, so its job summary lists
every prerequisite that is not ready, with its fix. It reports and never stops the run: the tests
after it still show what works.
"""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"

# workflow file -> the cluster the preflight checks
EXPECTED = {
    "lan-smoke-report.yml": "--cluster lan",
    "release-gate-lan.yml": "--cluster lan",
    "golden-path-acceptance-tests.yml": "--cluster aks",
}


def _steps(name: str) -> list[dict]:
    jobs = yaml.safe_load((WORKFLOWS / name).read_text())["jobs"]
    assert len(jobs) == 1, f"{name}: expected one job"
    return next(iter(jobs.values()))["steps"]


def _preflight_index(steps: list[dict]) -> int:
    found = [i for i, s in enumerate(steps) if "scripts/preflight.sh" in s.get("run", "")]
    assert len(found) == 1, "expected exactly one preflight step"
    return found[0]


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_preflight_runs_before_any_test(name: str) -> None:
    steps = _steps(name)
    i = _preflight_index(steps)
    kubeconfig = [j for j, s in enumerate(steps) if "KUBECONFIG" in s.get("run", "")]
    assert kubeconfig and kubeconfig[0] < i, f"{name}: the preflight needs the kubeconfig step before it"
    tests = [
        j
        for j, s in enumerate(steps)
        if any(t in s.get("run", "") for t in ("test-live-lan", "check-lan-cluster", "validate-golden-path"))
    ]
    assert tests and i < min(tests), f"{name}: the preflight must come before the cluster checks and tests"


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_preflight_checks_for_a_test_run_on_the_right_cluster(name: str) -> None:
    run = _steps(name)[_preflight_index(_steps(name))]["run"]
    assert "--for test" in run
    assert EXPECTED[name] in run
    assert "--plan" not in run, "CI never plans Terraform from the preflight"


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_preflight_reports_in_the_summary_and_never_stops_the_run(name: str) -> None:
    run = _steps(name)[_preflight_index(_steps(name))]["run"]
    assert "GITHUB_STEP_SUMMARY" in run
    assert "::warning::" in run
    assert "|| rc=$?" in run, "a failed preflight is caught, not left to fail the step"
    assert "exit" not in run and not _steps(name)[_preflight_index(_steps(name))].get("continue-on-error")
