"""scripts/nightly-issues.py keeps one issue per red nightly suite (#3419). A fake client: no real issue is touched."""

import importlib.util
import json
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
_spec = importlib.util.spec_from_file_location("nightly_issues", ROOT / "scripts" / "nightly-issues.py")
assert _spec is not None and _spec.loader is not None
nightly_issues = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nightly_issues)

BOT = "github-actions[bot]"
AKS_MARKER = nightly_issues.SUITE_MARKER.format("aks-smoke")


class FakeGitHub:
    """Runs, labels, issues and comments in memory, answering the REST paths the script uses."""

    def __init__(self, history: Path) -> None:
        self.history = history
        self.runs: dict[str, list[dict[str, Any]]] = {}
        self.issues: list[dict[str, Any]] = []
        self.comments: dict[int, list[dict[str, Any]]] = {}
        self.labels: list[dict[str, Any]] = []

    def night(self, run_id: int, conclusion: str, report: str = "", suite: str = "aks-smoke", **run: Any) -> int:
        """Finish a run, publish its report (if it left one), then sweep."""
        file = next(s.file for s in nightly_issues.SUITES if s.name == suite)
        url = f"https://github.com/o/r/actions/runs/{run_id}"
        base = {"id": run_id, "conclusion": conclusion, "event": "schedule", "run_attempt": 1, "html_url": url}
        base |= {"run_started_at": "2026-12-24T04:30:00Z", "updated_at": "2026-12-24T04:40:00Z"}
        self.runs[file] = [base | run]
        if report:
            body = {"environment": "staging", "conclusion": report, "summary": {"total": 40, "failed": 2}}
            body |= {"run_url": url, "finished_at": "2026-12-24T04:39:00Z"}
            self.publish(f"suite-{suite}-staging-20261224T043900Z", body)
        return nightly_issues.sweep(self, self.history)

    def publish(self, name: str, body: dict[str, Any]) -> None:
        (night := self.history / "2026-12-24").mkdir(exist_ok=True)
        (night / f"{name}.json").write_text(json.dumps(body))

    def states(self) -> list[str]:
        return [i["state"] for i in self.issues]

    def get(self, path: str) -> Any:
        if path.startswith("actions/workflows/"):
            return {"workflow_runs": self.runs.get(path.split("/")[2], [])}
        if path.startswith("actions/runs/"):
            steps = [{"name": "Checkout", "conclusion": "success"}, {"name": "Run `tests`", "conclusion": "failure"}]
            return {"jobs": [{"name": "smoke @paruff", "conclusion": "failure", "steps": steps}]}
        if path.startswith("labels"):
            return self.labels
        if "labels=" in path:  # GitHub left #3731 out of the label search, so one red run opened two issues (#3735)
            return []
        return self.issues if path.startswith("issues?") else self.comments.get(int(path.split("/")[1]), [])

    def send(self, method: str, path: str, body: dict[str, Any]) -> None:
        body = body | {"user": {"login": BOT}}
        if path == "labels":
            self.labels.append(body)
        elif path == "issues":
            assert body["labels"] == [label["name"] for label in self.labels], "the label must exist first"
            self.issues.insert(0, {"number": len(self.issues) + 1, "state": "open"} | body)
        elif method == "POST":
            self.comments.setdefault(int(path.split("/")[1]), []).append(body)
        else:
            next(i for i in self.issues if path == f"issues/{i['number']}").update(body)


@pytest.fixture
def gh(tmp_path: Path) -> FakeGitHub:
    return FakeGitHub(tmp_path)


def test_a_red_night_opens_one_issue_with_the_failing_checks_and_the_run(gh: FakeGitHub) -> None:
    for _ in range(3):  # every suite's publish sweeps again
        gh.night(1, "failure", "failure")
    (issue,) = gh.issues
    assert issue["title"] == "Nightly red: aks-smoke" and not gh.comments
    assert "2 of 40 checks failed" in issue["body"] and "actions/runs/1)" in issue["body"]
    assert "- `smoke @paruff: Run 'tests'`" in issue["body"], "names stay in code, so nobody is mentioned"


def test_a_second_red_run_comments_and_the_next_green_run_closes(gh: FakeGitHub) -> None:
    gh.night(1, "failure", "failure")
    gh.night(2, "failure", "failure")
    assert gh.states() == ["open"] and "actions/runs/2)" in gh.comments[1][0]["body"]
    gh.night(3, "success", "success")
    assert gh.states() == ["closed"] and "actions/runs/3)" in gh.comments[1][1]["body"]
    gh.issues[0]["state"] = "open"  # a person reopens it: the same green run must not close it again, its rerun does
    gh.night(3, "success", "success")
    assert gh.states() == ["open"] and len(gh.comments[1]) == 2
    gh.night(3, "success", "success", run_attempt=2)
    assert gh.states() == ["closed"]


def test_a_red_night_after_a_close_opens_a_new_issue_but_the_same_run_does_not(gh: FakeGitHub) -> None:
    gh.night(1, "failure", "failure")
    gh.issues[0]["state"] = "closed"  # by hand, while still red
    gh.night(1, "failure", "failure")
    assert gh.states() == ["closed"] and not gh.comments
    gh.night(2, "failure", "failure")
    assert gh.states() == ["open", "closed"]


@pytest.mark.parametrize("conclusion", ["cancelled", "skipped", "success"])
def test_no_data_neither_opens_nor_closes(gh: FakeGitHub, conclusion: str) -> None:
    """Cancelled, skipped, or green without the report aks-smoke always writes; and before that, no run at all."""
    gh.issues = [{"number": 1, "state": "open", "body": AKS_MARKER, "user": {"login": BOT}}]
    assert nightly_issues.sweep(gh, gh.history) == gh.night(2, conclusion) == 0
    assert gh.states() == ["open"] and not gh.comments
    gh.issues = []
    gh.night(3, conclusion)
    gh.night(4, "failure", "failure", event="workflow_run")  # the smoke run after a Terraform apply is not a night
    assert not gh.issues


def test_every_open_duplicate_closes_and_a_red_run_comments_on_the_oldest(gh: FakeGitHub) -> None:
    red = f"<!-- nightly-run: 1/1 -->\n{AKS_MARKER}"
    gh.issues = [{"number": n, "state": "open", "body": red, "user": {"login": BOT}} for n in (2, 1)]
    gh.issues.insert(0, gh.issues[0] | {"number": 3, "pull_request": {}})  # the bot opens pull requests too
    gh.night(1, "failure", "failure")
    assert not gh.comments
    gh.night(2, "failure", "failure")
    assert list(gh.comments) == [1]
    gh.night(3, "success", "success")
    assert gh.states() == ["open", "closed", "closed"]


def test_an_issue_a_person_opened_is_never_touched(gh: FakeGitHub) -> None:
    gh.issues = [{"number": 1, "state": "open", "body": AKS_MARKER, "user": {"login": "paruff"}}]
    gh.night(1, "success", "success")
    assert gh.states() == ["open"]
    gh.night(2, "failure", "failure")
    assert gh.states() == ["open", "open"] and not gh.comments


def test_the_lan_report_and_the_member_journeys_have_their_own_red(gh: FakeGitHub) -> None:
    """A failing test never fails the LAN smoke report's run, and the journeys write no report."""
    gh.night(1, "success", "failure", suite="lan-smoke-report")
    gh.night(2, "failure", suite="member-journeys")
    assert [i["title"] for i in gh.issues] == ["Nightly red: member-journeys", "Nightly red: lan-smoke-report"]
    gh.night(3, "success", suite="member-journeys")
    assert gh.states() == ["closed", "open"]


def test_golden_path_checks_are_named_without_their_messages(gh: FakeGitHub) -> None:
    results = [{"name": "Sync Status", "status": "FAIL", "message": "secret"}, {"name": "Health", "status": "PASS"}]
    for at in ("043500", "120000"):  # the second belongs to another run
        gh.publish(f"golden-path-gitops-java-validation-20261224-{at}", {"results": results})
        gh.publish(f"golden-path-admission-validation-20261224-{at}", {"tests": results})
    gh.night(1, "failure", "failure", suite="golden-path-verification")
    body = gh.issues[0]["body"]
    assert body.count("- `gitops-java: Sync Status`") == body.count("- `admission: Sync Status`") == 1
    assert "secret" not in body and "Health" not in body


def test_an_unreadable_suite_fails_the_run_but_not_the_others(gh: FakeGitHub) -> None:
    gh.runs["golden-path-verification.yml"] = [{"event": "schedule"}]
    assert gh.night(1, "failure") == 1
    assert len(gh.issues) == 1


def test_the_workflow_asks_only_for_issues_write_and_follows_every_suite() -> None:
    doc = yaml.safe_load((WORKFLOWS / "nightly-issues.yml").read_text())
    (job,) = doc["jobs"].values()
    assert doc["permissions"] == {} and job["permissions"] == {"issues": "write"}
    assert doc["concurrency"]["cancel-in-progress"] is False
    publisher = yaml.safe_load((WORKFLOWS / "publish-platform-status.yml").read_text())
    followed = {w for d in (doc, publisher) for w in d[True]["workflow_run"]["workflows"]}
    for suite in nightly_issues.SUITES:
        assert yaml.safe_load((WORKFLOWS / suite.file).read_text())["name"] in followed
