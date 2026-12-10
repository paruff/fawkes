"""Which feedback the automation picks, and what it loads, against a real PostgreSQL."""

import pytest
from asyncpg import Connection
from fastapi.testclient import TestClient

from .conftest import ADMIN

URL = "/api/v1/automation/process-validated"


def test_min_rating_keeps_that_rating_and_higher(client: TestClient) -> None:
    for rating in range(1, 6):
        body = {"rating": rating, "category": f"c{rating}", "comment": f"unique text number {rating}"}
        assert client.post("/api/v1/feedback", json=body).status_code == 201
    result = client.post(URL, headers=ADMIN, params={"min_rating": 4, "limit": 100})
    assert result.json()["processed"] == 2, result.text


def test_screenshots_are_not_loaded(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    body = {"rating": 1, "category": "c", "comment": "x", "screenshot": "aGVsbG8="}
    assert client.post("/api/v1/feedback", json=body).status_code == 201
    loaded: list[set[str]] = []
    real = Connection.fetch

    async def spy(self, query, *args, **kwargs):
        rows = await real(self, query, *args, **kwargs)
        loaded.extend(set(row.keys()) for row in rows if "comment" in row)
        return rows

    monkeypatch.setattr(Connection, "fetch", spy)
    assert client.post(URL, headers=ADMIN).json()["issues_created"] == 1
    assert loaded and all("screenshot" not in columns for columns in loaded)
