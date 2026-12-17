"""A production promotion waits on a protected GitHub environment and records who approved it (#3034, AC-P3-01 back end).

The workflow holds the approval gate and the record only. Syncing production after approval
depends on the production Rollout (#3029) and is not part of this change.
"""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/promote-to-production.yml"


def load() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())


def triggers() -> dict:
    wf = load()
    return wf.get("on") or wf[True]  # PyYAML reads the bare key `on` as True


def jobs() -> dict:
    return load()["jobs"]


def approval_job() -> dict:
    (job,) = [j for j in jobs().values() if "environment" in j]
    return job


def text(job: dict) -> str:
    return "\n".join(str(s) for s in job["steps"])


def test_only_a_person_starts_a_promotion() -> None:
    assert list(triggers()) == ["workflow_dispatch"]
    inputs = triggers()["workflow_dispatch"]["inputs"]
    assert set(inputs) == {"service", "version"}
    assert all(i["required"] for i in inputs.values())


def test_the_approval_job_waits_on_the_production_environment() -> None:
    assert approval_job()["environment"] == "production"


def test_the_approval_job_cannot_start_before_the_request_job() -> None:
    assert approval_job()["needs"] == "request"


def test_the_approval_is_recorded_with_approver_and_time() -> None:
    body = text(approval_job())
    assert "/approvals" in body
    assert approval_job()["permissions"]["actions"] == "read"
    assert "GITHUB_STEP_SUMMARY" in body
    assert "approver" in body.lower()


def test_a_failed_record_fails_the_job_instead_of_being_swallowed() -> None:
    body = text(approval_job())
    assert "set -euo pipefail" in body
    assert "|| true" not in body


def test_inputs_reach_shell_only_through_env() -> None:
    for job in jobs().values():
        for step in job["steps"]:
            assert "${{ inputs." not in step.get("run", ""), step


def test_every_job_is_bounded_and_logs_dora_timestamps() -> None:
    for job in jobs().values():
        assert job["timeout-minutes"] <= 60
        body = text(job)
        assert "job-start:" in body and "job-finish:" in body
        assert "github.sha" in body


def test_actions_are_pinned_to_a_commit() -> None:
    for job in jobs().values():
        for step in job["steps"]:
            uses = step.get("uses")
            if uses:
                assert len(uses.split("@")[1]) == 40, uses
