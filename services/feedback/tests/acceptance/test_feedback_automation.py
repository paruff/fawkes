"""Steps for feedback_automation.feature: the real service on PostgreSQL, GitHub and Mattermost faked (see conftest.py)."""

import re
from typing import Any

import httpx
import pytest
from app import ai_triage, github_integration, notifications
from fastapi.testclient import TestClient
from pytest_bdd import given, parsers, scenarios, then, when

from .conftest import ADMIN

scenarios("feedback_automation.feature")

Context = dict[str, Any]


@pytest.fixture
def ctx() -> Context:
    return {"ids": []}


def feedback(client: TestClient) -> dict[int, dict]:
    items = client.get("/api/v1/feedback", headers=ADMIN, params={"page_size": 100}).json()["items"]
    return {item["id"]: item for item in items}


def filed(github: list[httpx.Request]) -> list[httpx.Request]:
    return [r for r in github if r.method == "POST" and r.url.path.endswith("/issues")]


@given(parsers.parse('a "{kind}" rated {rating:d} in "{category}" saying "{comment}"'))
def submitted(client: TestClient, ctx: Context, kind: str, rating: int, category: str, comment: str) -> None:
    body = {"feedback_type": kind, "rating": rating, "category": category, "comment": comment}
    response = client.post("/api/v1/feedback", json=body)
    assert response.status_code == 201, response.text
    ctx["ids"].append(response.json()["id"])


@given(parsers.parse('{count:d} open "{kind}" items'))
def many(client: TestClient, ctx: Context, count: int, kind: str) -> None:
    for i in range(count):
        submitted(client, ctx, kind, 3, "Docs", f"Item {i}")


@given(parsers.parse('GitHub has an open issue "{title}"'))
def open_issue(open_issues: list[dict[str, Any]], title: str) -> None:
    open_issues.append({"number": 7, "title": title, "body": "", "html_url": "https://github.test/issues/7"})


@given("GitHub is not configured")
def no_github(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(github_integration, "GITHUB_TOKEN", None)
    monkeypatch.setattr(ai_triage, "GITHUB_TOKEN", None)


@given("notifications are switched off")
def notifications_off(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(notifications, "NOTIFICATION_ENABLED", False)


@when("an admin triages it", target_fixture="triage")
def triage(client: TestClient, ctx: Context) -> dict:
    response = client.post(f"/api/v1/feedback/{ctx['ids'][-1]}/triage", headers=ADMIN)
    assert response.status_code == 200, response.text
    return response.json()["triage"]


@then(parsers.parse('it is priority "{priority}" for milestone "{milestone}"'))
def priority(triage: dict, priority: str, milestone: str) -> None:
    assert (triage["priority"], triage["suggested_milestone"]) == (priority, milestone), triage["priority_details"]


@then(parsers.parse("the suggested labels include {labels}"))
def labels(triage: dict, labels: str) -> None:
    assert set(re.findall(r'"([^"]+)"', labels)) <= set(triage["suggested_labels"]), triage["suggested_labels"]


@then(parsers.parse('it is flagged as a duplicate of "{title}" and no issue is recommended'))
def duplicate(triage: dict, title: str) -> None:
    assert [d["title"] for d in triage["potential_duplicates"]] == [title]
    assert triage["should_create_issue"] is False


@when("an admin runs the automation", target_fixture="run")
def automation(client: TestClient) -> httpx.Response:
    return client.post("/api/v1/automation/process-validated", headers=ADMIN)


@when(parsers.parse("an admin runs the automation with a limit of {limit:d}"), target_fixture="run")
def automation_limited(client: TestClient, limit: int) -> httpx.Response:
    return client.post("/api/v1/automation/process-validated", headers=ADMIN, params={"limit": limit})


@then(parsers.parse("it reports {processed:d} processed, {created:d} issues created and {skipped:d} {_} skipped"))
def reported(run: httpx.Response, processed: int, created: int, skipped: int) -> None:
    assert run.status_code == 200, run.text
    result = run.json()
    assert (result["processed"], result["issues_created"], result["skipped_duplicates"]) == (
        processed,
        created,
        skipped,
    )


@then(parsers.parse('{count:d} GitHub issues are filed and linked to their feedback, which is now "{status}"'))
def linked(client: TestClient, github: list[httpx.Request], count: int, status: str) -> None:
    assert len(filed(github)) == count
    with_issue = [item for item in feedback(client).values() if item["github_issue_url"]]
    assert len(with_issue) == count
    assert {item["status"] for item in with_issue} == {status}


@then(parsers.parse('the duplicate feedback stays "{status}" without an issue'))
def duplicate_untouched(client: TestClient, ctx: Context, status: str) -> None:
    item = feedback(client)[ctx["ids"][-1]]
    assert (item["status"], item["github_issue_url"]) == (status, None)


@then(parsers.parse("Mattermost hears about {created:d} new issues, {duplicates:d} duplicate and a summary"))
def heard(mattermost: list[dict[str, Any]], created: int, duplicates: int) -> None:
    texts = [message.get("text", "") + str(message.get("attachments", "")) for message in mattermost]
    assert sum("New Issue Created" in t for t in texts) == created, texts
    assert sum("Duplicate Feedback" in t for t in texts) == duplicates, texts
    assert sum("Automation Summary" in t for t in texts) == 1, texts


@then(parsers.parse("it is refused with {status:d} because GitHub integration is not enabled"))
def refused(run: httpx.Response, status: int) -> None:
    assert run.status_code == status, run.text
    assert "GitHub integration not enabled" in run.json()["detail"]


@then("no GitHub issues are filed")
def none_filed(github: list[httpx.Request]) -> None:
    assert filed(github) == []


@then("nothing is posted to Mattermost")
def silent(mattermost: list[dict[str, Any]]) -> None:
    assert mattermost == []


@then(parsers.parse('Mattermost is alerted to a "{priority}" feedback'))
def alerted(mattermost: list[dict[str, Any]], priority: str) -> None:
    assert any(priority in str(message) for message in mattermost), mattermost
