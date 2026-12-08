"""The real feedback service on a throwaway PostgreSQL (the service's SQL is PostgreSQL-only).

GitHub and the Mattermost webhook are faked at their HTTP APIs: GitHub search returns `open_issues`, created issues are
recorded in `github`, and Mattermost posts in `mattermost`.
"""

import json
from collections.abc import Callable, Iterator
from typing import Any

import httpx
import pytest
from app import ai_triage, github_integration, notifications
from app import main as service
from fastapi.testclient import TestClient
from testcontainers.postgres import PostgresContainer

ADMIN_TOKEN = "acceptance-admin-token"  # pragma: allowlist secret
ADMIN = {"Authorization": f"Bearer {ADMIN_TOKEN}"}
GITHUB_TOKEN = "acceptance-github-token"  # pragma: allowlist secret
MATTERMOST = "https://mattermost.test/hooks/feedback"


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
def open_issues() -> list[dict[str, Any]]:
    """Open issues GitHub's search returns."""
    return []


@pytest.fixture
def mattermost() -> list[dict[str, Any]]:
    """Messages posted to the Mattermost webhook."""
    return []


@pytest.fixture
def client(
    database_url: str,
    github: list[httpx.Request],
    open_issues: list[dict[str, Any]],
    mattermost: list[dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[TestClient]:
    def upstream(request: httpx.Request) -> httpx.Response:
        if str(request.url).startswith(MATTERMOST):
            mattermost.append(json.loads(request.content))
            return httpx.Response(200)
        if request.url.path == "/search/issues":
            return httpx.Response(200, json={"items": open_issues})
        github.append(request)
        number = len(github)
        return httpx.Response(201, json={"number": number, "html_url": f"https://github.test/issues/{number}"})

    real = httpx.AsyncClient
    monkeypatch.setattr(service, "DATABASE_URL", database_url)
    monkeypatch.setattr(service, "ADMIN_TOKEN", ADMIN_TOKEN)
    monkeypatch.setattr(github_integration, "GITHUB_TOKEN", GITHUB_TOKEN)
    monkeypatch.setattr(ai_triage, "GITHUB_TOKEN", GITHUB_TOKEN)
    monkeypatch.setattr(notifications, "MATTERMOST_WEBHOOK_URL", MATTERMOST)
    monkeypatch.setattr(notifications, "NOTIFICATION_ENABLED", True)
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(upstream), **kw))
    with TestClient(service.app) as test_client:
        assert service.db_pool, "the service did not connect to PostgreSQL"
        test_client.portal.call(service.db_pool.execute, "TRUNCATE feedback RESTART IDENTITY")
        yield test_client
