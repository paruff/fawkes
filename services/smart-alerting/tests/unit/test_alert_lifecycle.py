"""Ingested alerts are stored whole, so get/acknowledge/resolve read and write the same record."""

from datetime import UTC, datetime

import fakeredis.aioredis
import pytest
from app import main
from app.correlation import AlertCorrelator


class Suppressor:
    async def should_suppress(self, group: dict) -> tuple[bool, str | None]:
        return False, None


class Router:
    async def route_alert_group(self, group: dict) -> list[str]:
        return []


@pytest.fixture
def wired(monkeypatch: pytest.MonkeyPatch) -> fakeredis.aioredis.FakeRedis:
    redis = fakeredis.aioredis.FakeRedis(server=fakeredis.FakeServer(), decode_responses=True)
    monkeypatch.setattr(main, "redis_client", redis)
    monkeypatch.setattr(main, "correlator", AlertCorrelator(redis))
    monkeypatch.setattr(main, "router", Router())
    monkeypatch.setattr(main, "suppression_engine", Suppressor())
    return redis


async def test_an_ingested_alert_can_be_read_acknowledged_and_resolved(
    wired: fakeredis.aioredis.FakeRedis,
) -> None:
    alert = main.Alert(
        labels={"alertname": "HighLatency", "service": "checkout"},
        startsAt=datetime.now(UTC),
    )
    await main.process_alerts([alert], "alertmanager")

    stored = await main.get_alert(alert.id)
    assert stored.id == alert.id

    await main.acknowledge_alert(alert.id)
    assert (await main.get_alert(alert.id)).acknowledged is True

    await main.resolve_alert(alert.id)
    resolved = await main.get_alert(alert.id)
    assert resolved.status == "resolved"
    assert resolved.resolved_at is not None


async def test_an_unknown_alert_is_404(wired: fakeredis.aioredis.FakeRedis) -> None:
    with pytest.raises(main.HTTPException) as exc_info:
        await main.get_alert("does-not-exist")
    assert exc_info.value.status_code == 404

    with pytest.raises(main.HTTPException) as exc_info:
        await main.acknowledge_alert("does-not-exist")
    assert exc_info.value.status_code == 404
