"""process_alerts: incoming alerts are grouped, then each group is suppressed or routed, and the counts recorded."""

from datetime import UTC, datetime

import fakeredis.aioredis
import pytest
from app import main
from app.correlation import AlertCorrelator
from prometheus_client import REGISTRY


class Suppressor:
    def __init__(self, reason: str | None) -> None:
        self.reason = reason

    async def should_suppress(self, group: dict) -> tuple[bool, str | None]:
        return self.reason is not None, self.reason


class Router:
    async def route_alert_group(self, group: dict) -> list[str]:
        return ["mattermost"]


def sample(name: str, **labels: str) -> float:
    return REGISTRY.get_sample_value(name, labels) or 0.0


def alert(service: str, instance: str = "pod-1") -> main.Alert:
    labels = {"service": service, "alertname": "HighLatency", "severity": "warning", "instance": instance}
    return main.Alert(labels=labels, startsAt=datetime.now(UTC))


@pytest.fixture
def wired(monkeypatch: pytest.MonkeyPatch) -> fakeredis.aioredis.FakeRedis:
    redis = fakeredis.aioredis.FakeRedis(server=fakeredis.FakeServer(), decode_responses=True)
    monkeypatch.setattr(main, "redis_client", redis)
    monkeypatch.setattr(main, "correlator", AlertCorrelator(redis))
    monkeypatch.setattr(main, "router", Router())
    return redis


async def test_a_group_that_is_not_suppressed_is_routed_and_counted_by_service(
    wired: fakeredis.aioredis.FakeRedis, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(main, "suppression_engine", Suppressor(None))
    grouped = sample("smart_alerting_grouped_total", service="checkout")
    routed = sample("smart_alerting_routed_total", channel="mattermost")

    await main.process_alerts([alert("checkout", "pod-1"), alert("checkout", "pod-2")], "alertmanager")

    assert sample("smart_alerting_grouped_total", service="checkout") == grouped + 1
    assert sample("smart_alerting_routed_total", channel="mattermost") == routed + 1
    assert await wired.get("stats:total_routed") == "2"


async def test_a_suppressed_group_is_counted_and_not_routed(
    wired: fakeredis.aioredis.FakeRedis, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(main, "suppression_engine", Suppressor("maintenance"))
    suppressed = sample("smart_alerting_suppressed_total", reason="maintenance")

    await main.process_alerts([alert("billing")], "alertmanager")

    assert sample("smart_alerting_suppressed_total", reason="maintenance") == suppressed + 1
    assert await wired.get("stats:total_suppressed") == "1"
    assert await wired.get("stats:total_routed") is None
