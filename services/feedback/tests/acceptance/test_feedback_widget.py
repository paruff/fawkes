"""Steps for feedback_widget.feature: the real service on PostgreSQL (see conftest.py)."""

import base64
import json
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from prometheus_client import REGISTRY
from pytest_bdd import given, parsers, scenarios, then, when

from .conftest import ADMIN

scenarios("feedback_widget.feature")

SCREENSHOT = base64.b64encode(b"\x89PNG\r\n\x1a\n not really a png").decode()
Context = dict[str, Any]


@pytest.fixture
def ctx() -> Context:
    return {}


def submitted(name: str, **labels: str) -> float:
    return REGISTRY.get_sample_value(name, labels) or 0.0


def submit(client: TestClient, ctx: Context, **fields: Any) -> httpx.Response:
    body: dict[str, Any] = {"rating": 4, "category": "Docs", "comment": "Useful"} | fields
    ctx["before"] = submitted("feedback_submissions_total", category=body["category"], rating=str(body["rating"]))
    ctx["response"] = response = client.post("/api/v1/feedback", json=body)
    if response.status_code == 201:
        ctx.setdefault("ids", []).append(response.json()["id"])
    return response


def accepted(ctx: Context) -> dict:
    assert ctx["response"].status_code == 201, ctx["response"].text
    return ctx["response"].json()


@when("I check the feedback service health", target_fixture="health")
def check_health(client: TestClient) -> dict:
    return client.get("/health").json()


@then("it reports itself healthy with its database connected")
def healthy(health: dict) -> None:
    assert (health["status"], health["service"], health["database_connected"]) == ("healthy", "feedback-service", True)


@when(parsers.parse('I submit a rating of {rating:d} in "{category}" saying "{comment}"'))
def submit_rating(client: TestClient, ctx: Context, rating: int, category: str, comment: str) -> None:
    submit(client, ctx, rating=rating, category=category, comment=comment)


@then(parsers.parse('the feedback is accepted as "{status}" with a positive sentiment'))
def accepted_open(ctx: Context, status: str) -> None:
    feedback = accepted(ctx)
    assert (feedback["status"], feedback["sentiment"]) == (status, "positive")
    assert feedback["sentiment_compound"] > 0


@then(parsers.parse('the submission is counted for "{category}" with rating {rating:d}'))
def counted(ctx: Context, category: str, rating: int) -> None:
    assert submitted("feedback_submissions_total", category=category, rating=str(rating)) == ctx["before"] + 1


@when("an admin refreshes the metrics")
def refresh_metrics(client: TestClient) -> None:
    assert client.post("/api/v1/metrics/refresh", headers=ADMIN).status_code == 200


@then(parsers.parse('a positive average sentiment is exported for "{category}"'))
def sentiment_exported(category: str) -> None:
    assert submitted("feedback_sentiment_score", category=category, sentiment="positive") > 0


@then("the feedback is refused because the rating must be between 1 and 5")
def refused_rating(ctx: Context) -> None:
    response = ctx["response"]
    assert response.status_code == 422, response.text
    errors = {(tuple(e["loc"]), e["type"]) for e in response.json()["detail"]}
    assert (("body", "rating"), "less_than_equal") in errors


@when(parsers.parse('I submit a "{kind}" in "{category}" saying "{comment}"'))
def submit_type(client: TestClient, ctx: Context, kind: str, category: str, comment: str) -> None:
    submit(client, ctx, feedback_type=kind, category=category, comment=comment)


@then(parsers.parse('the submission is accepted as a "{kind}"'))
def accepted_type(ctx: Context, kind: str) -> None:
    assert accepted(ctx)["feedback_type"] == kind


@then("the submission is refused as an unknown type")
def refused_type(ctx: Context) -> None:
    assert ctx["response"].status_code == 400, ctx["response"].text
    assert "Invalid feedback_type" in ctx["response"].json()["detail"]


@when(parsers.parse('I submit a bug report with a screenshot from "{browser}" on "{agent}"'))
def submit_screenshot(client: TestClient, ctx: Context, browser: str, agent: str) -> None:
    submit(client, ctx, feedback_type="bug_report", screenshot=SCREENSHOT, browser_info=browser, user_agent=agent)


@then(parsers.parse('the feedback is accepted with a screenshot from "{browser}" on "{agent}"'))
def accepted_screenshot(ctx: Context, browser: str, agent: str) -> None:
    feedback = accepted(ctx)
    assert (feedback["has_screenshot"], feedback["browser_info"], feedback["user_agent"]) == (True, browser, agent)


@then("an admin can retrieve the same screenshot")
def retrieve_screenshot(client: TestClient, ctx: Context) -> None:
    response = client.get(f"/api/v1/feedback/{ctx['ids'][-1]}/screenshot", headers=ADMIN)
    assert response.status_code == 200, response.text
    assert SCREENSHOT in json.dumps(response.json())


@given("feedback has been submitted")
def some_feedback(client: TestClient, ctx: Context) -> None:
    submit(client, ctx)


@then(parsers.parse("listing feedback without a token is refused with {status:d}"))
def list_anonymous(client: TestClient, status: int) -> None:
    assert client.get("/api/v1/feedback").status_code == status


@then(parsers.parse("listing feedback with the wrong token is refused with {status:d}"))
def list_wrong_token(client: TestClient, status: int) -> None:
    assert client.get("/api/v1/feedback", headers={"Authorization": "Bearer wrong"}).status_code == status


@then("an admin can list the feedback")
def list_admin(client: TestClient, ctx: Context) -> None:
    response = client.get("/api/v1/feedback", headers=ADMIN)
    assert response.status_code == 200, response.text
    assert [item["id"] for item in response.json()["items"]] == ctx["ids"]


@given(parsers.parse('ratings of {a:d} and {b:d} in "{first}" and {c:d} in "{second}" have been submitted'))
def several(client: TestClient, ctx: Context, a: int, b: int, first: str, c: int, second: str) -> None:
    for rating, category in ((a, first), (b, first), (c, second)):
        assert submit(client, ctx, rating=rating, category=category).status_code == 201


@when(parsers.parse('an admin marks the first feedback "{status}"'))
def mark(client: TestClient, ctx: Context, status: str) -> None:
    response = client.put(f"/api/v1/feedback/{ctx['ids'][0]}/status", json={"status": status}, headers=ADMIN)
    assert response.status_code == 200, response.text


@then(parsers.parse('the first feedback is "{status}"'))
def first_status(client: TestClient, ctx: Context, status: str) -> None:
    items = client.get("/api/v1/feedback", headers=ADMIN).json()["items"]
    assert {item["id"]: item["status"] for item in items}[ctx["ids"][0]] == status


@then(
    parsers.parse(
        'the statistics show {total:d} submissions averaging {average:d} stars, {count:d} in "{category}" '
        "and {resolved:d} resolved"
    )
)
def statistics(client: TestClient, total: int, average: int, count: int, category: str, resolved: int) -> None:
    stats = client.get("/api/v1/feedback/stats", headers=ADMIN).json()
    assert (stats["total_feedback"], stats["average_rating"]) == (total, average)
    assert (stats["by_category"][category], stats["by_status"]["resolved"]) == (count, resolved)


@when(parsers.parse('I submit a bug report in "{category}" and ask for a GitHub issue'))
def submit_for_github(client: TestClient, ctx: Context, category: str) -> None:
    submit(client, ctx, feedback_type="bug_report", category=category, create_github_issue=True)


@then(parsers.parse('a GitHub issue labelled "{first}" and "{second}" is created'))
def github_issue(ctx: Context, github: list[httpx.Request], first: str, second: str) -> None:
    accepted(ctx)
    issues = [r for r in github if r.method == "POST" and r.url.path.endswith("/issues")]
    assert len(issues) == 1, github
    assert {first, second} <= set(json.loads(issues[0].content)["labels"])


@then("the feedback links to that issue")
def linked(client: TestClient, ctx: Context) -> None:
    items = client.get("/api/v1/feedback", headers=ADMIN).json()["items"]
    assert items[0]["github_issue_url"] == "https://github.test/issues/1"
