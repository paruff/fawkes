"""The Update GitOps job queues auto-merge instead of a merge loop that always fails (#3149, option 1).

main-protection requires four status checks that only report after the bump PR opens, so the job's
five immediate `gh pr merge` attempts were always refused and every service build ended red. The job
now opens the PR and runs `gh pr merge --auto --squash`; GitHub merges once the rules are met.
"""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/reusable-python-service-golden-path.yml"


def _step() -> dict:
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["update-gitops"]["steps"]
    return next(s for s in steps if "gh pr create" in s.get("run", ""))


def test_the_job_queues_auto_merge_once():
    run = _step()["run"]
    assert 'gh pr merge "${BRANCH}" --auto --squash' in run
    assert run.count("gh pr merge") == 1


def test_no_retry_loop_or_failure_after_the_pr_opens():
    run = _step()["run"]
    assert "for attempt" not in run
    assert "Failed to merge GitOps PR" not in run


def test_the_comment_no_longer_claims_zero_required_reviews():
    assert "so the bot can merge it immediately" not in _step()["run"]
