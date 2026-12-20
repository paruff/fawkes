"""A bad reference or value is the caller's error, not a server error."""

from unittest.mock import MagicMock

import pytest
from app import main as service
from app.database import get_db
from app.main import app
from fastapi.testclient import TestClient
from sqlalchemy.exc import DataError, IntegrityError

SECRET = "DETAIL: Key (category_id)=(999) is not present in table hunter2"


@pytest.mark.parametrize("error, status", [(IntegrityError, 409), (DataError, 422)])
def test_database_rejection_is_a_client_error_without_internals(error, status, monkeypatch):
    session = MagicMock()
    failure = error("INSERT INTO t", {}, Exception(SECRET))
    for method in ("add", "commit", "flush", "execute", "query"):
        getattr(session, method).side_effect = failure
    app.dependency_overrides[get_db] = lambda: session
    monkeypatch.setattr(service, "INSIGHTS_API_TOKEN", "test-insights-token")
    try:
        response = TestClient(app, raise_server_exceptions=False).post(
            "/categories",
            json={"name": "n", "slug": "n"},
            headers={"Authorization": "Bearer test-insights-token"},
        )
    finally:
        app.dependency_overrides.pop(get_db)
    assert response.status_code == status, response.text
    assert "hunter2" not in response.text and "INSERT" not in response.text


def test_requests_without_the_token_are_rejected(monkeypatch):
    monkeypatch.setattr(service, "INSIGHTS_API_TOKEN", "configured-token")
    response = TestClient(app).post("/categories", json={"name": "n", "slug": "n"})
    assert response.status_code == 401


def test_requests_are_rejected_when_no_token_is_configured(monkeypatch):
    monkeypatch.setattr(service, "INSIGHTS_API_TOKEN", "")
    response = TestClient(app).get("/tags")
    assert response.status_code == 503
