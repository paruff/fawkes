"""The routes that store data need the shared bearer token; the read routes stay open."""

import pytest
from app import main
from fastapi.testclient import TestClient

from .test_error_responses import BODIES

WRITE_ROUTES = sorted(BODIES)


@pytest.fixture
def saved(monkeypatch: pytest.MonkeyPatch) -> list:
    """What reached the database session."""
    stored: list = []

    async def commit(session):
        stored.extend(session.new)

    monkeypatch.setattr("sqlalchemy.ext.asyncio.AsyncSession.commit", commit)
    return stored


def post(path: str, headers: dict) -> int:
    return TestClient(main.app).post(path, json=BODIES[path], headers=headers).status_code


def test_every_write_route_is_covered():
    writes = {p for p, ops in main.app.openapi()["paths"].items() if set(ops) - {"get"}}
    assert writes == set(WRITE_ROUTES)


@pytest.mark.parametrize("path", WRITE_ROUTES)
@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "s3cret"},
        {"Authorization": "Bearer "},
        {"Authorization": "Bearer wrong"},
        {"Authorization": "Bearer wr\u00f6ng".encode("latin-1")},
    ],
    ids=["none", "no scheme", "empty", "wrong", "non-ascii"],
)
def test_a_missing_or_wrong_token_is_refused(auth, saved, path, headers):
    assert post(path, headers) == 401
    assert saved == []


@pytest.mark.parametrize("path", WRITE_ROUTES)
@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer "}, {"Authorization": "Bearer anything"}])
def test_writes_are_refused_until_a_token_is_configured(monkeypatch, saved, path, headers):
    monkeypatch.setattr(main, "API_TOKEN", "")
    assert post(path, headers) == 503
    assert saved == []


@pytest.mark.parametrize("path", WRITE_ROUTES)
def test_the_right_token_is_accepted(auth, saved, path):
    assert post(path, auth) == 200
    assert len(saved) == 1
