"""The Focalboard API calls do not exist yet, so the sync routes must not report success."""

from unittest.mock import MagicMock

import pytest
from app.database import get_db
from app.main import app
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("POST", "/api/v1/focalboard/sync", {"board_id": "b"}),
        ("POST", "/api/v1/focalboard/work-items/1/sync-to-focalboard", None),
    ],
)
def test_sync_says_it_is_not_implemented(method: str, path: str, body: dict | None) -> None:
    app.dependency_overrides[get_db] = lambda: MagicMock()
    try:
        assert TestClient(app).request(method, path, json=body).status_code == 501
    finally:
        app.dependency_overrides.pop(get_db)
