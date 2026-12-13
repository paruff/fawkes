"""Unit tests for friction-bot signature/token verification."""

import hashlib
import hmac
import time
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def mock_env(monkeypatch):
    """Mock environment variables for verification."""
    monkeypatch.setenv("SLACK_SIGNING_SECRET", "test-signing-secret")
    monkeypatch.setenv("BOT_TOKEN", "test-bot-token")
    monkeypatch.setenv("INSIGHTS_API_URL", "http://localhost:8000")


def slack_signature(secret: str, timestamp: str, body: bytes) -> str:
    """Compute a valid Slack v0 signature for test payloads."""
    basestring = f"v0:{timestamp}:{body.decode()}"
    return "v0=" + hmac.new(secret.encode(), basestring.encode(), hashlib.sha256).hexdigest()


def test_verify_slack_signature_valid(mock_env):
    from app.main import verify_slack_signature

    ts = str(int(time.time()))
    body = b"token=abc&text=hello"
    sig = slack_signature("test-signing-secret", ts, body)

    assert verify_slack_signature(ts, body, sig) is True


def test_verify_slack_signature_invalid(mock_env):
    from app.main import verify_slack_signature

    ts = str(int(time.time()))
    body = b"token=abc&text=hello"

    assert verify_slack_signature(ts, body, "v0=deadbeef") is False


def test_verify_slack_signature_missing_headers(mock_env):
    from app.main import verify_slack_signature

    assert verify_slack_signature("", b"body", "") is False


def test_verify_slack_signature_stale_timestamp(mock_env):
    from app.main import verify_slack_signature

    stale_ts = str(int(time.time()) - 600)  # 10 minutes old
    body = b"token=abc&text=hello"
    sig = slack_signature("test-signing-secret", stale_ts, body)

    assert verify_slack_signature(stale_ts, body, sig) is False


def test_verify_slack_signature_unconfigured_secret_refuses(monkeypatch):
    """Without a secret nothing can be verified, not even a signature made with the empty secret."""
    from app import main

    monkeypatch.setattr(main, "SLACK_SIGNING_SECRET", "")
    ts = str(int(time.time()))

    assert main.verify_slack_signature(ts, b"body", slack_signature("", ts, b"body")) is False


def post_slack(monkeypatch, configured: str, body: bytes, signature: str | bytes | None):
    """Send a slash command to a bot with the given secret; return the response and the Insights API mock."""
    from app import main

    monkeypatch.setattr(main, "SLACK_SIGNING_SECRET", configured)
    headers: dict = {
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Slack-Request-Timestamp": str(int(time.time())),
    }
    if signature is not None:
        headers["X-Slack-Signature"] = signature
    with patch("app.main.send_to_insights_api", return_value={"id": "123"}) as insights:
        response = TestClient(main.app).post("/slack/slash/friction", content=body, headers=headers)
    return response, insights


@pytest.mark.parametrize("signature", [None, "v0=anything"])
def test_slack_endpoint_answers_503_until_a_secret_is_configured(monkeypatch, signature):
    response, insights = post_slack(monkeypatch, "", b"text=Title+%7C+desc&user_name=alice", signature)

    assert response.status_code == 503
    insights.assert_not_called()


@pytest.mark.parametrize(
    ("body", "signature"),
    [
        (b"text=Title", None),
        (b"text=Title", "v0=wrong"),
        (b"text=Title", "v0=wr\u00f6ng".encode("latin-1")),
        (b"text=\xff", "v0=wrong"),
    ],
    ids=["missing", "wrong", "non-ascii signature", "non-utf8 body"],
)
def test_slack_endpoint_rejects_a_missing_or_wrong_signature(monkeypatch, body, signature):
    response, insights = post_slack(monkeypatch, "s3cret", body, signature)

    assert response.status_code == 401
    insights.assert_not_called()


def test_slack_endpoint_rejects_invalid_signature(mock_env):
    from app.main import app

    client = TestClient(app)
    ts = str(int(time.time()))

    response = client.post(
        "/slack/slash/friction",
        data={"token": "x", "text": "Title | desc", "user_name": "alice"},
        headers={"X-Slack-Request-Timestamp": ts, "X-Slack-Signature": "v0=invalid"},
    )
    assert response.status_code == 401


def test_slack_endpoint_accepts_valid_signature(mock_env):
    from app.main import app

    client = TestClient(app)
    body = b"token=x&text=Title+%7C+desc&user_name=alice"
    ts = str(int(time.time()))
    sig = slack_signature("test-signing-secret", ts, body)

    with patch("app.main.send_to_insights_api", return_value={"id": "123"}):
        response = client.post(
            "/slack/slash/friction",
            content=body,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "X-Slack-Request-Timestamp": ts,
                "X-Slack-Signature": sig,
            },
        )

    assert response.status_code == 200
    assert "Friction point logged" in response.json()["text"]


def test_mattermost_endpoint_rejects_invalid_token(mock_env):
    from app.main import app

    client = TestClient(app)

    response = client.post(
        "/mattermost/slash/friction",
        data={"token": "wrong-token", "text": "Title | desc", "user_name": "alice"},
    )
    assert response.status_code == 403


def test_mattermost_endpoint_accepts_valid_token(mock_env):
    from app.main import app

    client = TestClient(app)

    with patch("app.main.send_to_insights_api", return_value={"id": "123"}):
        response = client.post(
            "/mattermost/slash/friction",
            data={"token": "test-bot-token", "text": "Title | desc", "user_name": "alice"},
        )

    assert response.status_code == 200
    assert "Friction point logged" in response.json()["text"]


def post_mattermost(monkeypatch, configured: str, form: dict[str, str]):
    """Send a slash command to a bot with the given token; return the response and the Insights API mock."""
    from app import main

    monkeypatch.setattr(main, "BOT_TOKEN", configured)
    with patch("app.main.send_to_insights_api", return_value={"id": "123"}) as insights:
        response = TestClient(main.app).post(
            "/mattermost/slash/friction", data={"text": "Title | desc", "user_name": "alice", **form}
        )
    return response, insights


@pytest.mark.parametrize("form", [{}, {"token": ""}, {"token": "anything"}])
def test_mattermost_endpoint_answers_503_until_a_token_is_configured(monkeypatch, form):
    response, insights = post_mattermost(monkeypatch, "", form)

    assert response.status_code == 503
    insights.assert_not_called()


@pytest.mark.parametrize("form", [{}, {"token": "wrong"}, {"token": "wr\u00f6ng"}])
def test_mattermost_endpoint_rejects_a_missing_or_wrong_token(monkeypatch, form):
    response, insights = post_mattermost(monkeypatch, "s3cret", form)

    assert response.status_code == 403
    insights.assert_not_called()


def test_friction_cannot_be_logged_outside_the_slash_commands():
    from app.main import app

    with patch("app.main.send_to_insights_api", return_value={"id": "123"}) as insights:
        response = TestClient(app).post("/api/v1/friction", json={"title": "Title", "description": "desc"})

    assert response.status_code == 404
    insights.assert_not_called()
