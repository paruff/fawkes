"""Steps for feedback_bot.feature: the real bot, with the feedback service faked at its HTTP API."""

import json
from collections.abc import Iterator
from typing import Any

import httpx
import pytest
from app import main as bot
from fastapi.testclient import TestClient
from prometheus_client import REGISTRY
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("feedback_bot.feature")


@pytest.fixture
def service() -> dict[str, Any]:
    """The fake feedback service: what it received, and whether it is up."""
    return {"received": [], "up": True}


@pytest.fixture
def client(service: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    def feedback_api(request: httpx.Request) -> httpx.Response:
        if not service["up"]:
            raise httpx.ConnectError("connection refused", request=request)
        assert request.url == f"{bot.FEEDBACK_API_URL}/api/v1/feedback"
        service["received"].append(json.loads(request.content))
        return httpx.Response(201, json={"id": len(service["received"])})

    real = httpx.AsyncClient
    monkeypatch.setattr(bot, "BOT_TOKEN", "")
    monkeypatch.setattr(bot.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(feedback_api), **kw))
    with TestClient(bot.app) as test_client:
        yield test_client


def errors() -> float:
    labels = {"platform": "mattermost", "status": "error", "sentiment": "unknown", "category": "unknown"}
    return REGISTRY.get_sample_value("feedback_bot_logs_total", labels) or 0.0


@given("the feedback service is down")
def down(service: dict[str, Any]) -> None:
    service["up"] = False
    service["errors_before"] = errors()


@given(parsers.parse('the bot\'s token is "{token}"'))
def token(client: TestClient, monkeypatch: pytest.MonkeyPatch, token: str) -> None:
    monkeypatch.setattr(bot, "BOT_TOKEN", token)


@when("I check the bot health", target_fixture="health")
def check_health(client: TestClient) -> dict:
    return client.get("/health").json()


@then(parsers.parse('it reports itself healthy as "{name}"'))
def healthy(health: dict, name: str) -> None:
    assert health == {"status": "healthy", "service": name}


def slash(client: TestClient, user: str, text: str, token: str | None = None) -> str:
    form = {"user_name": user, "user_id": "u1", "channel_id": "c1", "text": text}
    if token is not None:
        form["token"] = token
    response = client.post("/mattermost/slash/feedback", data=form)
    assert response.status_code == 200, response.text
    assert response.json()["response_type"] == "ephemeral"
    return response.json()["text"]


@when(parsers.parse('"{user}" sends "/feedback" with no text'), target_fixture="reply")
def send_empty(client: TestClient, user: str) -> str:
    return slash(client, user, "")


@when(parsers.parse('"{user}" sends "/feedback {text}" with token "{token}"'), target_fixture="reply")
def send_with_token(client: TestClient, user: str, text: str, token: str) -> str:
    return slash(client, user, text, token)


@when(parsers.re(r'"(?P<user>[^"]+)" sends "/feedback (?P<text>[^"]+)"$'), target_fixture="reply")
def send(client: TestClient, user: str, text: str) -> str:
    return slash(client, user, text)


@then("the reply explains the usage with examples")
def usage(reply: str) -> None:
    assert "**Usage:**" in reply and "**Examples:**" in reply
    assert "/feedback The new UI is amazing!" in reply


@then("nothing is submitted to the feedback service")
def nothing(service: dict[str, Any]) -> None:
    assert service["received"] == []


@then(parsers.parse('the feedback service receives a {rating:d} star "{category}" feedback from "{user}"'))
def received_feedback(service: dict[str, Any], rating: int, category: str, user: str) -> None:
    [sent] = service["received"]
    assert (sent["rating"], sent["category"], sent["email"]) == (rating, category, f"{user}@{bot.EMAIL_DOMAIN}")


@then(parsers.parse('the reply shows a {sentiment} sentiment, the "{category}" category and {rating:d} stars'))
def analysis(reply: str, sentiment: str, category: str, rating: int) -> None:
    assert "Feedback submitted successfully" in reply
    assert f"**Sentiment:** {sentiment}" in reply and f"**Category:** {category}" in reply
    assert f"({rating}/5)" in reply and "**ID:** #1" in reply


@then(parsers.parse('the feedback service receives feedback in "{category}"'))
def received_category(service: dict[str, Any], category: str) -> None:
    assert service["received"][-1]["category"] == category


@then(parsers.parse('the feedback service receives "{source}" as the source and "{user}" as the user'))
def received_source(service: dict[str, Any], source: str, user: str) -> None:
    metadata = service["received"][-1]["metadata"]
    assert (metadata["source"], metadata["user_name"]) == (source, user)


@then("the reply says the feedback could not be submitted, without internals")
def friendly(reply: str) -> None:
    assert "Error submitting feedback" in reply
    assert "connection refused" not in reply and "Traceback" not in reply


@then("the failure is counted")
def counted(service: dict[str, Any]) -> None:
    assert errors() == service["errors_before"] + 1


@then("the reply says the token is invalid")
def invalid(reply: str) -> None:
    assert reply == "⚠️ Invalid token"
