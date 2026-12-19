"""CI runs the Kyverno policy tests whenever the policies or their tests change (#2723)."""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/platform-policy-ci.yml"


def load() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())


def triggers() -> dict:
    wf = load()
    return wf.get("on") or wf[True]  # PyYAML reads the bare key `on` as True


def test_a_job_runs_make_test_policies() -> None:
    runs = [s.get("run", "") for job in load()["jobs"].values() for s in job.get("steps", [])]
    assert any("make test-policies" in r for r in runs)


def test_changes_to_the_policy_tests_trigger_it() -> None:
    for event in ("pull_request", "push"):
        assert "tests/kyverno/**" in triggers()[event]["paths"], event
