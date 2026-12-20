"""Submitting a pulse survey against a real PostgreSQL."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from app import database, main
from fastapi.testclient import TestClient
from sqlalchemy import select

PULSE = {"flow_state_days": 3, "valuable_work_pct": 50, "cognitive_load": 3, "friction_incidents": False}


@pytest.fixture
def token(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> str:
    async def accept(*_args, **_kwargs) -> bool:
        return True

    monkeypatch.setattr(main.space_metrics_client, "submit_pulse_survey", accept)
    monkeypatch.setattr(main, "mattermost_client", None)
    database.async_session_factory.configure(expire_on_commit=False)  # as in app/database.py
    assert client.post("/api/v1/survey/distribute", json={"type": "pulse"}).status_code == 200

    async def first() -> str:
        async with main.get_db_session() as session:
            return (await session.execute(select(main.SurveyRecipient.token).limit(1))).scalar_one()

    return client.portal.call(first)


def test_a_missing_body_is_the_callers_error(client: TestClient, token: str) -> None:
    assert client.post(f"/api/v1/survey/{token}/submit").status_code == 422


def test_parallel_submits_record_one_response(client: TestClient, token: str) -> None:
    with ThreadPoolExecutor(12) as pool:
        codes = list(
            pool.map(lambda _: client.post(f"/api/v1/survey/{token}/submit", json=PULSE).status_code, range(12))
        )
    assert sorted(codes) == [200] + [400] * 11
    assert client.get("/api/v1/survey/campaigns").json()[0]["total_responses"] == 1


def test_management_routes_require_the_admin_token(client: TestClient) -> None:
    client.headers.pop("Authorization")
    assert client.post("/api/v1/survey/distribute", json={"type": "pulse"}).status_code == 401
    assert client.get("/api/v1/survey/campaigns").status_code == 401
    assert client.get("/api/v1/nasa-tlx/assessments").status_code == 401
    assert client.get("/api/v1/analytics/response-rate").status_code == 401


def test_management_routes_refuse_when_no_token_is_configured(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(main, "ADMIN_TOKEN", "")
    assert client.get("/api/v1/survey/campaigns").status_code == 503


def test_a_failed_space_metrics_sync_is_reported(
    client: TestClient, token: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def reject(*_args, **_kwargs) -> bool:
        return False

    monkeypatch.setattr(main.space_metrics_client, "submit_pulse_survey", reject)
    response = client.post(f"/api/v1/survey/{token}/submit", json=PULSE)
    assert response.status_code == 200
    assert "sync failed" in response.json()["message"].lower()
