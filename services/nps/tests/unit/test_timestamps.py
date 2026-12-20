"""survey_links and survey_responses use TIMESTAMP; asyncpg refuses aware datetimes."""

from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from app import main
from fastapi.testclient import TestClient

AWARE = datetime(2026, 1, 1, 12, 0, tzinfo=timezone(timedelta(hours=2)))


class Conn:
    """Records query arguments and rejects what asyncpg would reject."""

    def __init__(self, row=None):
        self.row = row
        self.args: list = []

    def _record(self, args):
        for value in args:
            assert not (isinstance(value, datetime) and value.tzinfo), f"aware datetime sent: {value}"
        self.args.extend(args)

    async def execute(self, _query, *args):
        self._record(args)

    async def fetchval(self, _query, *args):
        self._record(args)
        return 1

    async def fetchrow(self, _query, *args):
        self._record(args)
        return self.row

    @asynccontextmanager
    async def transaction(self):
        yield


def pool(conn):
    class Pool:
        @asynccontextmanager
        async def acquire(self):
            yield conn

    return patch.object(main, "db_pool", Pool())


def test_generating_a_link_sends_a_naive_expiry(monkeypatch):
    conn = Conn()
    monkeypatch.setattr(main, "NPS_API_TOKEN", "test-nps-token")
    with pool(conn):
        response = TestClient(main.app).post(
            "/api/v1/survey/generate",
            params={"user_id": "u", "email": "a@b.co"},
            headers={"Authorization": "Bearer test-nps-token"},
        )
    assert response.status_code == 200, response.text
    assert any(isinstance(value, datetime) for value in conn.args)


def test_management_routes_require_the_token(monkeypatch):
    monkeypatch.setattr(main, "NPS_API_TOKEN", "test-nps-token")
    client = TestClient(main.app)
    assert client.post("/api/v1/survey/generate", params={"user_id": "u", "email": "a@b.co"}).status_code == 401
    assert client.get("/api/v1/nps/metrics").status_code == 401


def test_management_routes_refuse_when_no_token_is_configured(monkeypatch):
    monkeypatch.setattr(main, "NPS_API_TOKEN", "")
    assert TestClient(main.app).get("/api/v1/nps/metrics").status_code == 503


async def test_metrics_periods_are_naive_even_when_the_caller_is_not():
    row = {"promoters": 1, "passives": 0, "detractors": 0, "total": 1, "total_responses": 1}
    conn = Conn(row)
    await main.calculate_nps(conn, start_date=AWARE, end_date=None)
    assert conn.args[0] == datetime(2026, 1, 1, 10, 0)


def test_a_stored_naive_expiry_can_be_compared():
    link = {"responded": False, "expires_at": datetime(2000, 1, 1), "user_id": "u"}
    conn = Conn(link)
    client = TestClient(main.app, raise_server_exceptions=False)
    with pool(conn):
        page = client.get("/survey/token")
        submit = client.post("/api/v1/survey/token/submit", json={"score": 9})
    assert page.status_code in (200, 400, 410) and "xpired" in page.text, page.text
    assert submit.status_code == 400, submit.text


def test_non_ascii_token_is_rejected_with_401_not_a_server_error(monkeypatch):
    """hmac.compare_digest raises TypeError on a non-ASCII str, which would surface as a 500."""
    monkeypatch.setattr(main, "NPS_API_TOKEN", "test-nps-token")
    response = TestClient(main.app, raise_server_exceptions=False).get(
        "/api/v1/nps/metrics", headers={"Authorization": "Bearer caf\xe9".encode("latin-1")}
    )
    assert response.status_code == 401
