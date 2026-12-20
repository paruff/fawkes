"""Collectors and endpoints against a real (SQLite) database."""

from datetime import datetime, timedelta, timezone

import pytest
from app import database, metrics
from app.collectors import (
    collect_efficiency_metrics,
    collect_performance_metrics,
    collect_satisfaction_metrics,
)
from app.main import app
from app.models import Base, SpaceEfficiency, SpacePerformance, SpaceSatisfaction
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

NOW = datetime.now(timezone.utc).replace(tzinfo=None)
SINCE, UNTIL = NOW - timedelta(days=30), NOW + timedelta(minutes=1)


@pytest.fixture
async def sessions(tmp_path, monkeypatch):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path}/space.db", poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(database, "AsyncSessionLocal", maker)
    return maker


async def _add(maker, *rows):
    async with maker() as session:
        session.add_all(rows)
        await session.commit()


async def _collect(maker, collector):
    async with maker() as session:
        return await collector(session, SINCE, UNTIL)


async def test_a_true_zero_is_reported_not_hidden(sessions):
    await _add(sessions, SpacePerformance(timestamp=NOW, change_failure_rate=0.0, mttr_minutes=0.0))
    result = await _collect(sessions, collect_performance_metrics)
    assert result.change_failure_rate == 0.0
    assert result.mttr_minutes == 0.0


async def test_satisfaction_below_the_threshold_is_hidden(sessions):
    await _add(sessions, SpaceSatisfaction(timestamp=NOW, nps_score=-100.0, satisfaction_rating=1.0, response_count=4))
    result = await _collect(sessions, collect_satisfaction_metrics)
    assert (result.nps_score, result.satisfaction_rating, result.response_count) == (None, None, 4)


async def test_satisfaction_at_the_threshold_is_shown(sessions):
    await _add(sessions, SpaceSatisfaction(timestamp=NOW, nps_score=0.0, response_count=5))
    assert (await _collect(sessions, collect_satisfaction_metrics)).nps_score == 0.0


@pytest.mark.parametrize("responses, expected", [(4, None), (5, 3.0)])
async def test_pulse_answers_need_the_threshold(sessions, responses, expected):
    rows = [SpaceEfficiency(timestamp=NOW, flow_state_days=3.0, cognitive_load_avg=3.0) for _ in range(responses)]
    await _add(sessions, *rows)
    result = await _collect(sessions, collect_efficiency_metrics)
    assert (result.flow_state_days, result.cognitive_load_avg) == (expected, expected)


async def test_a_database_failure_is_not_reported_as_zeros(sessions, monkeypatch):
    async def broken(*_args, **_kwargs):
        raise RuntimeError("database is down")

    monkeypatch.setattr("sqlalchemy.ext.asyncio.AsyncSession.execute", broken)
    with pytest.raises(RuntimeError):
        await _collect(sessions, collect_performance_metrics)
    with pytest.raises(RuntimeError):
        await metrics.expose_prometheus_metrics()
    client = TestClient(app)
    assert client.get("/metrics").status_code == 500
    assert client.get("/api/v1/metrics/space").status_code == 500


@pytest.mark.parametrize("path", ["", "/performance"])
async def test_time_range_is_used(sessions, path):
    old = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=3)
    await _add(sessions, SpacePerformance(timestamp=old, build_success_rate=80.0))
    client = TestClient(app)
    url = f"/api/v1/metrics/space{path}"

    def rate(time_range):
        body = client.get(url, params={"time_range": time_range}).json()
        return body.get("performance", body)["build_success_rate"]

    assert rate("24h") is None
    assert rate("7d") == 80.0


@pytest.mark.parametrize(
    "dimension", ["", "/satisfaction", "/performance", "/activity", "/communication", "/efficiency"]
)
def test_unknown_time_range_is_rejected(dimension):
    response = TestClient(app).get(f"/api/v1/metrics/space{dimension}", params={"time_range": "1y"})
    assert response.status_code == 422


def _health_samples(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.startswith("space_devex_health_score ")]


async def test_no_data_exports_no_health_score(sessions):
    # A placeholder 0 fired DevExHealthScoreCritical on an empty database.
    assert _health_samples(await metrics.expose_prometheus_metrics()) == []


async def test_data_exports_the_health_score(sessions):
    just_now = datetime.now(timezone.utc).replace(tzinfo=None)
    await _add(sessions, SpacePerformance(timestamp=just_now, change_failure_rate=0.0))
    assert _health_samples(await metrics.expose_prometheus_metrics()) == ["space_devex_health_score 100.0"]
