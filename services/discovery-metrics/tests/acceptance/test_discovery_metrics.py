"""Steps for discovery_metrics.feature: the real service and exporter on SQLite, and the real Grafana dashboard JSON."""

import json
import re
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from app import database
from app.main import app
from fastapi.testclient import TestClient
from prometheus_client.parser import text_string_to_metric_families
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

scenarios("discovery_metrics.feature")

DASHBOARD = Path(__file__).resolve().parents[4] / "platform/apps/grafana/dashboards/discovery-metrics-dashboard.json"

Context = dict[str, Any]


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    # shortcut: SQLite stands in for PostgreSQL, so Postgres-only behaviour (enums, timezones) is not covered here.
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    database.Base.metadata.create_all(engine)
    monkeypatch.setattr(database, "SessionLocal", sessionmaker(bind=engine))
    with TestClient(app) as test_client:
        yield test_client
    engine.dispose()


@pytest.fixture
def ctx() -> Context:
    return {}


def ok(response: Any, status: int = 200) -> dict:
    assert response.status_code == status, response.text
    return response.json()


def exported(client: TestClient) -> dict[str, float]:
    text = metrics_text(client)
    return {s.name: s.value for f in text_string_to_metric_families(text) for s in f.samples if not s.labels}


def metrics_text(client: TestClient) -> str:
    response = client.get("/metrics")
    assert response.status_code == 200, response.text
    return response.text


def now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)  # the service stores naive UTC


def interview(client: TestClient, role: str = "Backend Engineer", team: str = "Platform Team") -> dict:
    body = {"participant_role": role, "participant_team": team, "interviewer": "PM", "scheduled_date": f"{now()}"}
    return ok(client.post("/api/v1/interviews", json=body), 201)


def insight(client: TestClient, category: str = "Developer Experience", interview_id: int | None = None) -> dict:
    body: dict[str, Any] = {
        "title": "Deploying is confusing",
        "description": "New developers struggle",
        "category": category,
    }
    body |= {"priority": "high", "source": "interview", "interview_id": interview_id}
    return ok(client.post("/api/v1/insights", json=body), 201)


def experiment(client: TestClient, insight_id: int | None = None) -> dict:
    body: dict[str, Any] = {
        "name": "Deployment wizard",
        "description": "Guided deploys",
        "hypothesis": "Wizard cuts deploy errors",
    }
    body |= {"success_criteria": "Error rate halves", "insight_id": insight_id}
    return ok(client.post("/api/v1/experiments", json=body), 201)


@when("I check the service health", target_fixture="health")
def check_health(client: TestClient) -> dict:
    return ok(client.get("/health"))


@then(parsers.parse('it reports itself healthy as "{name}" with its database connected'))
def healthy(health: dict, name: str) -> None:
    assert (health["status"], health["service"], health["database_connected"]) == ("healthy", name, True)


@when(parsers.parse('I schedule an interview with a "{role}" from "{team}"'))
def schedule(client: TestClient, ctx: Context, role: str, team: str) -> None:
    ctx["interview"] = interview(client, role, team)


@given("a completed interview")
def completed_interview(client: TestClient, ctx: Context) -> None:
    schedule(client, ctx, "Backend Engineer", "Platform Team")
    complete(client, ctx, 45, 3)


@when(parsers.parse("I complete the interview today after {minutes:d} minutes with {insights:d} insights"))
def complete(client: TestClient, ctx: Context, minutes: int, insights: int) -> None:
    body = {
        "status": "completed",
        "completed_date": now().isoformat(),
        "duration_minutes": minutes,
        "insights_generated": insights,
    }
    ctx["interview"] = ok(client.put(f"/api/v1/interviews/{ctx['interview']['id']}", json=body))


@then(parsers.parse('the interview is "{status}"'))
def interview_status(client: TestClient, ctx: Context, status: str) -> None:
    assert ok(client.get(f"/api/v1/interviews/{ctx['interview']['id']}"))["status"] == status


@then("it counts as an interview in the last 7 days")
def recent_interview(client: TestClient) -> None:
    assert exported(client)["discovery_interviews_last_7d"] == 1


@when(parsers.parse('I capture a "{category}" insight from that interview'))
def capture(client: TestClient, ctx: Context, category: str) -> None:
    ctx["insight"] = insight(client, category, ctx["interview"]["id"])


@then(parsers.parse('the insight is a "{status}" linked to the interview'))
def insight_draft(client: TestClient, ctx: Context, status: str) -> None:
    found = ok(client.get(f"/api/v1/insights/{ctx['insight']['id']}"))
    assert (found["status"], found["interview_id"]) == (status, ctx["interview"]["id"])


@given("a validated insight")
def validated_insight(client: TestClient, ctx: Context) -> None:
    ctx["insight"] = insight(client)
    validate(client, ctx, 7)


@when(parsers.parse("I validate the insight {days:d} days after it was captured"))
def validate(client: TestClient, ctx: Context, days: int) -> None:
    validated = datetime.fromisoformat(ctx["insight"]["captured_date"]) + timedelta(days=days)
    body = {"status": "validated", "validated_date": validated.isoformat()}
    ctx["insight"] = ok(client.put(f"/api/v1/insights/{ctx['insight']['id']}", json=body))


@then(parsers.parse('the insight is "{status}" with a time to validation of {days:d} days'))
def insight_validated(client: TestClient, ctx: Context, status: str, days: int) -> None:
    found = ok(client.get(f"/api/v1/insights/{ctx['insight']['id']}"))
    assert (found["status"], found["time_to_validation_days"]) == (status, days)
    assert exported(client)["discovery_avg_time_to_validation_days"] == days


@when("I plan an experiment for that insight")
def plan_experiment(client: TestClient, ctx: Context) -> None:
    ctx["experiment"] = experiment(client, ctx["insight"]["id"])


@then(parsers.parse('the experiment is "{status}" and linked to the insight'))
def experiment_planned(client: TestClient, ctx: Context, status: str) -> None:
    found = ok(client.get(f"/api/v1/experiments/{ctx['experiment']['id']}"))
    assert (found["status"], found["insight_id"]) == (status, ctx["insight"]["id"])


@when(parsers.parse("I complete the experiment as validated with a {roi:d} percent return"))
def complete_experiment(client: TestClient, ctx: Context, roi: int) -> None:
    body = {"status": "completed", "results": "Error rate reduced by 60%", "validated": True, "roi_percentage": roi}
    ctx["experiment"] = ok(client.put(f"/api/v1/experiments/{ctx['experiment']['id']}", json=body))


@then(parsers.parse('the experiment is "{status}", validated, with a {roi:d} percent return'))
def experiment_completed(client: TestClient, ctx: Context, status: str, roi: int) -> None:
    found = ok(client.get(f"/api/v1/experiments/{ctx['experiment']['id']}"))
    assert (found["status"], found["validated"], found["roi_percentage"]) == (status, True, roi)


@given(parsers.parse("completed experiments with returns of {a:d}, {b:d} and {c:d} percent"))
def experiments_with_returns(client: TestClient, ctx: Context, a: int, b: int, c: int) -> None:
    for roi in (a, b, c):
        ctx["experiment"] = experiment(client)
        complete_experiment(client, ctx, roi)


@then(parsers.parse("the exported average experiment return is about {roi:f} percent"))
def average_return(client: TestClient, roi: float) -> None:
    assert exported(client)["discovery_experiments_avg_roi_percentage"] == pytest.approx(roi, abs=0.01)


@when("I propose a feature")
def propose(client: TestClient, ctx: Context) -> None:
    body = {"feature_name": "Deployment Wizard", "description": "Guided deployment workflow"}
    ctx["feature"] = ok(client.post("/api/v1/features", json=body), 201)


@then(parsers.parse('the feature is "{status}"'))
def feature_status(client: TestClient, ctx: Context, status: str) -> None:
    assert ok(client.get(f"/api/v1/features/{ctx['feature']['id']}"))["status"] == status


@when(parsers.parse("the feature is validated {validate:d} days and shipped {ship:d} days after it was proposed"))
def ship(client: TestClient, ctx: Context, validate: int, ship: int) -> None:
    url = f"/api/v1/features/{ctx['feature']['id']}"
    proposed = datetime.fromisoformat(ctx["feature"]["proposed_date"])
    ok(
        client.put(
            url, json={"status": "validated", "validated_date": (proposed + timedelta(days=validate)).isoformat()}
        )
    )
    ok(client.put(url, json={"status": "building"}))
    ok(client.put(url, json={"status": "shipped", "shipped_date": (proposed + timedelta(days=ship)).isoformat()}))


@then(parsers.parse('the feature is "{status}" with {validate:d} days to validate and {ship:d} days to ship'))
def shipped(client: TestClient, ctx: Context, status: str, validate: int, ship: int) -> None:
    found = ok(client.get(f"/api/v1/features/{ctx['feature']['id']}"))
    assert (found["status"], found["time_to_validate_days"], found["time_to_ship_days"]) == (status, validate, ship)
    assert exported(client)["discovery_features_shipped"] == 1


@when(parsers.parse("{rate:f} percent of users adopt it with a satisfaction of {score:f}"))
def adopt(client: TestClient, ctx: Context, rate: float, score: float) -> None:
    body = {"adoption_rate": rate, "user_satisfaction": score}
    found = ok(client.put(f"/api/v1/features/{ctx['feature']['id']}", json=body))
    assert (found["adoption_rate"], found["user_satisfaction"]) == (rate, score)


@then(parsers.parse("the exported feature adoption rate is {rate:f}"))
def adoption_rate(client: TestClient, rate: float) -> None:
    assert exported(client)["discovery_feature_adoption_rate"] == rate


@given(parsers.parse("{total:d} insights, of which {validated:d} are validated and {implemented:d} implemented"))
def insights_by_status(client: TestClient, total: int, validated: int, implemented: int) -> None:
    statuses = ["validated"] * validated + ["implemented"] * implemented
    for i in range(total):
        created = insight(client)
        if i < len(statuses):
            ok(client.put(f"/api/v1/insights/{created['id']}", json={"status": statuses[i]}))


@then(parsers.parse("the validation rate is {rate:d} percent, in the statistics and in Prometheus"))
def validation_rate(client: TestClient, rate: int) -> None:
    assert ok(client.get("/api/v1/statistics"))["validation_rate"] == pytest.approx(rate)
    assert exported(client)["discovery_validation_rate"] == pytest.approx(rate)


@when(parsers.parse('"{team}" records {insights:d} insights over the {weeks:d} weeks from {start}'))
def team_record(client: TestClient, ctx: Context, team: str, insights: int, weeks: int, start: str) -> None:
    begin = datetime.fromisoformat(start)
    body = {
        "team_name": team,
        "period_start": begin.isoformat(),
        "period_end": (begin + timedelta(weeks=weeks)).isoformat(),
        "insights_generated": insights,
    }
    ctx["team"] = ok(client.post("/api/v1/team-performance", json=body), 201)


@then(parsers.parse("the team's discovery velocity is {velocity:d} insights per week"))
def velocity(ctx: Context, velocity: int) -> None:
    assert ctx["team"]["discovery_velocity"] == velocity


@given("discovery activity has been recorded")
def activity(client: TestClient, ctx: Context) -> None:
    completed_interview(client, ctx)
    capture(client, ctx, "Developer Experience")


@then("every metric on the Discovery Metrics dashboard is exported by the service")
def dashboard_metrics(client: TestClient) -> None:
    dashboard = json.loads(DASHBOARD.read_text())["dashboard"]
    charted = {
        name
        for panel in dashboard["panels"]
        for target in panel.get("targets", [])
        for name in re.findall(r"\bdiscovery_\w+", target["expr"])
    }
    families = {f.name for f in text_string_to_metric_families(metrics_text(client))}
    assert charted, "the dashboard charts no discovery metrics"
    assert charted <= families, f"charted but not exported: {sorted(charted - families)}"


@then(parsers.parse("the dashboard refreshes every {seconds:d} seconds"))
def refresh(seconds: int) -> None:
    assert json.loads(DASHBOARD.read_text())["dashboard"]["refresh"] == f"{seconds}s"
