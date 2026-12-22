"""The review-tier workflow labels each PR and holds High-tier PRs for the owner (#3183, batch 3)."""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/review-tier.yml"


def load() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())


def triggers() -> dict:
    wf = load()
    return wf.get("on") or wf[True]  # PyYAML reads the bare key `on` as True


def job() -> dict:
    (only,) = load()["jobs"].values()
    return only


def text() -> str:
    return WORKFLOW.read_text()


def test_runs_on_pull_requests_and_on_reviews() -> None:
    assert "pull_request" in triggers()
    assert "pull_request_review" in triggers()


def test_does_not_use_pull_request_target() -> None:
    assert "pull_request_target" not in triggers()


def test_check_is_named_owner_review() -> None:
    assert job()["name"] == "owner-review"


def test_job_is_bounded_and_logs_dora_timestamps() -> None:
    assert job()["timeout-minutes"] <= 5
    body = text()
    assert "job-start:" in body
    assert "job-finish:" in body
    assert "github.sha" in body


def test_permissions_are_minimal() -> None:
    perms = load()["permissions"]
    assert perms == {"contents": "read", "pull-requests": "write"}


def test_every_action_is_pinned_to_a_sha() -> None:
    for step in job()["steps"]:
        uses = step.get("uses")
        if uses:
            assert len(uses.split("@")[1].split()[0]) == 40, uses


def test_uses_the_tier_script_and_no_secrets() -> None:
    body = text()
    assert "scripts/review-tier.py" in body
    assert "secrets." not in body


def test_the_reviewer_is_a_person_not_the_organization() -> None:
    """Since the repo moved to the uFawkes org, github.repository_owner is the org, which can't review.

    A high-tier PR then waits forever for an approval nobody can give (PR #3476).
    """
    owner = job()["env"]["OWNER"]
    assert "repository_owner" not in owner
    assert "paruff" in owner


def test_applies_a_risk_label_for_each_tier() -> None:
    body = text()
    for tier in ("low", "medium", "high"):
        assert f"risk:{tier}" in body
