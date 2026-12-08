"""The real feedback service on a throwaway PostgreSQL (the service's SQL is PostgreSQL-only), GitHub faked at its API."""

from collections.abc import Callable, Iterator

import httpx
import pytest
from app import github_integration
from app import main as service
from fastapi.testclient import TestClient
from testcontainers.community.postgres import PostgresContainer

ADMIN_TOKEN = "acceptance-admin-token"  # pragma: allowlist secret
ADMIN = {"Authorization": f"Bearer {ADMIN_TOKEN}"}


def pytest_bdd_apply_tag(tag: str, function: Callable) -> bool | None:
    if not tag.startswith("known-gap-"):
        return None
    pytest.mark.xfail(strict=True, reason=f"Known gap, see paruff/fawkes#{tag.removeprefix('known-gap-')}")(function)
    return True


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    with PostgresContainer("postgres:16.4-alpine", driver=None) as postgres:
        yield postgres.get_connection_url()


@pytest.fixture
def github() -> list[httpx.Request]:
    """Issues the service files on GitHub during a scenario."""
    return []


@pytest.fixture
def client(database_url: str, github: list[httpx.Request], monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    def fake_github(request: httpx.Request) -> httpx.Response:
        github.append(request)
        number = len(github)
        return httpx.Response(201, json={"number": number, "html_url": f"https://github.test/issues/{number}"})

    real = httpx.AsyncClient
    monkeypatch.setattr(service, "DATABASE_URL", database_url)
    monkeypatch.setattr(service, "ADMIN_TOKEN", ADMIN_TOKEN)
    monkeypatch.setattr(github_integration, "GITHUB_TOKEN", "acceptance-github-token")  # pragma: allowlist secret
    monkeypatch.setattr(
        github_integration.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(fake_github), **kw)
    )
    with TestClient(service.app) as test_client:
        assert service.db_pool, "the service did not connect to PostgreSQL"
        test_client.portal.call(service.db_pool.execute, "TRUNCATE feedback RESTART IDENTITY")
        yield test_client
