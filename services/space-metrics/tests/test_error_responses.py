"""A failure is logged in full and reported to the caller without internals."""

import logging

import pytest
from app.main import app
from fastapi.testclient import TestClient

SECRET = "password=hunter2 host=db.internal SELECT * FROM space_efficiency"
BODIES = {
    "/api/v1/friction/log": {"title": "t", "description": "d", "severity": "low", "category": "ci"},
    "/api/v1/surveys/pulse/submit": {"flow_state_days": 3, "valuable_work_percentage": 60, "cognitive_load": 3},
}


def _routes():
    return [
        (method.upper(), path)
        for path, operations in app.openapi()["paths"].items()
        for method in operations
        if path != "/health"
    ]


@pytest.fixture
def broken_database(monkeypatch):
    async def broken(*_args, **_kwargs):
        raise RuntimeError(SECRET)

    monkeypatch.setattr("sqlalchemy.ext.asyncio.AsyncSession.execute", broken)
    monkeypatch.setattr("sqlalchemy.ext.asyncio.AsyncSession.commit", broken)


@pytest.mark.parametrize("method, path", _routes())
def test_no_route_returns_the_error_text(broken_database, auth, caplog, method, path):
    with caplog.at_level(logging.ERROR):
        response = TestClient(app, raise_server_exceptions=False).request(
            method, path, json=BODIES.get(path), headers=auth
        )
    assert response.status_code == 500, response.text
    assert "hunter2" not in response.text and "SELECT" not in response.text, response.text
    assert "hunter2" in caplog.text, "the real error must still be logged"
