"""The real DevEx survey service on a throwaway PostgreSQL (asyncpg), so its SQL runs as it does in production."""

from collections.abc import Callable, Iterator

import pytest
from app import database
from app import main as service
from app.main import app
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from testcontainers.community.postgres import PostgresContainer

ADMIN_TOKEN = "acceptance-survey-admin-token"  # pragma: allowlist secret
ADMIN = {"Authorization": f"Bearer {ADMIN_TOKEN}"}


def pytest_bdd_apply_tag(tag: str, function: Callable) -> bool | None:
    if not tag.startswith("known-gap-"):
        return None
    pytest.mark.xfail(strict=True, reason=f"Known gap, see paruff/fawkes#{tag.removeprefix('known-gap-')}")(function)
    return True


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    with PostgresContainer("postgres:16.4-alpine", driver="asyncpg") as postgres:
        yield postgres.get_connection_url()


@pytest.fixture
def client(database_url: str, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    engine = create_async_engine(database_url, poolclass=NullPool)
    monkeypatch.setattr(database, "engine", engine)
    monkeypatch.setattr(database, "async_session_factory", async_sessionmaker(engine, class_=AsyncSession))
    monkeypatch.setattr(service, "ADMIN_TOKEN", ADMIN_TOKEN)
    with TestClient(app) as test_client:
        test_client.headers.update(ADMIN)
        yield test_client
        test_client.portal.call(_drop_all, engine)


async def _drop_all(engine) -> None:  # type: ignore[no-untyped-def]
    async with engine.begin() as conn:
        await conn.run_sync(database.Base.metadata.drop_all)
