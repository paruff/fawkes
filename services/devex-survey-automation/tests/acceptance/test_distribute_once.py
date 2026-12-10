"""Parallel distribute calls create one campaign and message each person once."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from app import database, main
from fastapi.testclient import TestClient


def test_parallel_distribute_sends_one_batch(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[str] = []

    class Mattermost:
        async def send_pulse_survey(self, email: str, _user: str, _url: str) -> bool:
            sent.append(email)
            return True

    monkeypatch.setattr(main, "mattermost_client", Mattermost())
    database.async_session_factory.configure(expire_on_commit=False)  # as in app/database.py
    with ThreadPoolExecutor(12) as pool:
        codes = list(
            pool.map(lambda _: client.post("/api/v1/survey/distribute", json={"type": "pulse"}).status_code, range(12))
        )
    assert sorted(codes) == [200] + [400] * 11
    assert sorted(sent) == sorted(set(sent))
