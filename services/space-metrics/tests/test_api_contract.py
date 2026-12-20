"""Every SPACE endpoint answers with the fields clients read, against a real (SQLite) database; replaces space-metrics.feature."""

import pytest
from app import database
from app.main import app
from app.models import Base
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

DIMENSION_FIELDS = {
    "satisfaction": {"nps_score", "satisfaction_rating", "response_count"},
    "performance": {"deployment_frequency", "lead_time_hours", "change_failure_rate"},
    "activity": {"commits_count", "pull_requests_count", "active_developers_count"},
    "communication": {"avg_review_time_hours", "cross_team_prs"},
    "efficiency": {"flow_state_days", "valuable_work_percentage", "friction_incidents"},
}


@pytest.fixture
async def client(tmp_path, monkeypatch):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path}/space.db", poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    monkeypatch.setattr(database, "AsyncSessionLocal", async_sessionmaker(engine, expire_on_commit=False))
    return TestClient(app)


def test_health_names_the_service(client):
    assert {k: client.get("/health").json()[k] for k in ("status", "service")} == {
        "status": "healthy",
        "service": "space-metrics",
    }


def test_overview_has_all_five_dimensions(client):
    assert set(DIMENSION_FIELDS) <= client.get("/api/v1/metrics/space").json().keys()


@pytest.mark.parametrize("dimension", sorted(DIMENSION_FIELDS))
def test_each_dimension_returns_its_fields(client, dimension):
    response = client.get(f"/api/v1/metrics/space/{dimension}")
    assert response.status_code == 200
    assert DIMENSION_FIELDS[dimension] <= response.json().keys()


def test_logged_friction_is_counted(client, auth):
    incident = {"title": "Slow CI", "description": "PipelineRuns over 30 minutes", "severity": "high"}
    assert client.post("/api/v1/friction/log", json=incident, headers=auth).json()["status"] == "success"
    assert client.get("/api/v1/metrics/space/efficiency").json()["friction_incidents"] == 1


def test_pulse_survey_is_accepted_and_validated(client, auth):
    answer = {"valuable_work_percentage": 65.0, "flow_state_days": 3.0, "cognitive_load": 2.0}
    assert client.post("/api/v1/surveys/pulse/submit", json=answer, headers=auth).json()["status"] == "success"
    too_much = {**answer, "valuable_work_percentage": 150.0}
    assert client.post("/api/v1/surveys/pulse/submit", json=too_much, headers=auth).status_code == 422


def test_pulse_survey_records_the_friction_flag(client, auth):
    answer = {
        "valuable_work_percentage": 65.0,
        "flow_state_days": 3.0,
        "cognitive_load": 2.0,
        "friction_experienced": True,
    }
    assert client.post("/api/v1/surveys/pulse/submit", json=answer, headers=auth).status_code == 200
    assert client.get("/api/v1/metrics/space/efficiency").json()["friction_incidents"] == 1


def test_activity_below_the_anonymity_threshold_is_hidden(client):
    import asyncio
    from datetime import datetime, timezone

    from app import database
    from app.models import SpaceActivity

    async def seed() -> None:
        async with database.AsyncSessionLocal() as session:
            session.add(
                SpaceActivity(
                    timestamp=datetime.now(timezone.utc),
                    commits_count=100,
                    pull_requests_count=20,
                    active_developers_count=1,
                )
            )
            await session.commit()

    asyncio.run(seed())
    activity = client.get("/api/v1/metrics/space/activity").json()
    assert activity["commits_count"] == 0
    assert activity["active_developers_count"] == 0


def test_health_score_is_a_bounded_score_with_a_status(client):
    body = client.get("/api/v1/metrics/space/health").json()
    assert 0 <= body["health_score"] <= 100
    assert body["status"] in {"excellent", "good", "needs_improvement"}


@pytest.mark.parametrize(
    "metric", ["space_devex_health_score", "space_nps_score", "space_deployment_frequency", "space_commits_total"]
)
def test_prometheus_metrics_are_exposed(client, metric):
    assert f"# TYPE {metric} " in client.get("/metrics").text  # no data yet: declared, without a value
