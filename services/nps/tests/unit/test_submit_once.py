"""Two submits with one token store one response: claiming the link is the guard, not the earlier read."""

from contextlib import asynccontextmanager
from datetime import datetime

from app import main
from fastapi.testclient import TestClient


class RacedConn:
    """The link reads as unanswered, but a parallel request has already claimed it."""

    def __init__(self) -> None:
        self.inserted = False

    async def fetchrow(self, query: str, *_args):
        sql = " ".join(query.split()).upper()
        if sql.startswith("UPDATE SURVEY_LINKS"):
            assert "RESPONDED = FALSE" in sql and "RETURNING" in sql, sql
            return None
        if sql.startswith("INSERT INTO SURVEY_RESPONSES"):
            self.inserted = True
            return {
                "id": 1,
                "user_id": "u",
                "score": 9,
                "comment": None,
                "score_type": "promoter",
                "created_at": datetime(2026, 1, 1),
            }
        return {"responded": False, "expires_at": datetime(2999, 1, 1), "user_id": "u"}

    async def execute(self, _query: str, *_args) -> str:
        return "UPDATE 0"

    @asynccontextmanager
    async def transaction(self):
        yield


def test_a_link_claimed_by_a_parallel_request_is_rejected(monkeypatch) -> None:
    conn = RacedConn()

    class Pool:
        @asynccontextmanager
        async def acquire(self):
            yield conn

    monkeypatch.setattr(main, "db_pool", Pool())
    response = TestClient(main.app).post("/api/v1/survey/tok/submit", json={"score": 9})
    assert response.status_code == 400, response.text
    assert conn.inserted is False
