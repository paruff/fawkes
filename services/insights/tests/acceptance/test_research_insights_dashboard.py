"""Steps for research_insights_dashboard.feature: real insights in SQLite, the real exporter, the real dashboard JSON."""

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from app.models import Category, Insight, Tag
from app.prometheus_exporter import update_prometheus_metrics
from prometheus_client import REGISTRY
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("research_insights_dashboard.feature")

DASHBOARD = Path(__file__).resolve().parents[4] / "platform/apps/grafana/dashboards/research-insights-dashboard.json"
NOW = datetime.now(timezone.utc).replace(tzinfo=None)


def metric(name: str, **labels: str) -> float | None:
    return REGISTRY.get_sample_value(name, labels)


def category(db, name: str) -> Category:
    found = db.query(Category).filter_by(name=name).first()
    if not found:
        found = Category(name=name, slug=name.lower().replace(" ", "-"))
        db.add(found)
        db.flush()
    return found


def add(
    db,
    count: int,
    status: str = "draft",
    cat: str | None = None,
    published_at: datetime | None = None,
    created_at: datetime | None = None,
) -> None:
    for i in range(count):
        db.add(
            Insight(
                title=f"{status} {i}",
                description="d",
                author="researcher",
                status=status,
                category_id=category(db, cat).id if cat else None,
                published_at=published_at or (NOW - timedelta(days=90) if status == "published" else None),
                created_at=created_at or NOW - timedelta(days=120),
            )
        )
    db.commit()


@given(parsers.parse("{drafts:d} draft insights and {old:d} insights published months ago"))
def drafts_and_old(db_session, drafts: int, old: int) -> None:
    add(db_session, drafts)
    add(db_session, old, "published")


@given(parsers.parse("{week:d} insights published in the last 7 days and {month:d} more earlier in the last 30 days"))
def recently_published(db_session, week: int, month: int) -> None:
    add(db_session, week, "published", published_at=NOW - timedelta(days=2))
    add(db_session, month, "published", published_at=NOW - timedelta(days=20))


@given("research insights with these statuses:")
def insights_by_status(db_session, datatable) -> None:
    for status, count in datatable[1:]:
        add(db_session, int(count), status)


@given(parsers.parse('{total:d} "{cat}" insights, {published:d} of them published'))
def category_insights(db_session, total: int, cat: str, published: int) -> None:
    add(db_session, published, "published", cat)
    add(db_session, total - published, "draft", cat)


@given(parsers.parse('a "{cat}" insight published {hours:d} hours after it was recorded'))
@given(parsers.parse('another "{cat}" insight published {hours:d} hours after it was recorded'))
def timed_insight(db_session, cat: str, hours: int) -> None:
    created = NOW - timedelta(days=30)
    add(db_session, 1, "published", cat, published_at=created + timedelta(hours=hours), created_at=created)


@given("tags used this often:")
def tag_usage(db_session, datatable) -> None:
    for name, uses in datatable[1:]:
        db_session.add(Tag(name=name, slug=name, usage_count=int(uses)))
    db_session.commit()


@when("the dashboard numbers are refreshed")
def refresh(db_session) -> None:
    update_prometheus_metrics(db_session)


@then(parsers.parse("the dashboard shows {total:d} total insights and {validated:d} validated insights"))
def overview_totals(total: int, validated: int) -> None:
    assert (metric("research_insights_total"), metric("research_insights_validated")) == (total, validated)


@then(parsers.parse("it shows {week:d} published in the last 7 days and {month:d} in the last 30 days"))
def overview_recent(week: int, month: int) -> None:
    assert metric("research_insights_published_last_7d") == week
    assert metric("research_insights_published_last_30d") == month


@then("the dashboard shows these counts by status:")
def status_counts(datatable) -> None:
    for status, count in datatable[1:]:
        assert metric("research_insights_by_status", status=status) == int(count), status


@then(parsers.parse('the validation rate for "{cat}" is {rate:d} percent'))
def validation_rate(cat: str, rate: int) -> None:
    assert metric("research_insights_validation_rate", category=cat) == pytest.approx(rate)


@then(parsers.parse('the time to action for "{cat}" is {hours:d} hours'))
def time_to_action(cat: str, hours: int) -> None:
    assert metric("research_insights_time_to_action_seconds", category=cat) == pytest.approx(hours * 3600)


@then(parsers.parse('"{tag}" is the most used tag with {uses:d} uses'))
def top_tag(tag: str, uses: int) -> None:
    samples = [s for m in REGISTRY.collect() if m.name == "research_tag_usage_count" for s in m.samples]
    top = max(samples, key=lambda s: s.value)
    assert (top.labels["tag"], top.value) == (tag, uses)


@when(parsers.parse('I open the "{title}"'), target_fixture="dashboard")
def open_dashboard(title: str) -> dict:
    data = json.loads(DASHBOARD.read_text())
    data = data.get("dashboard", data)
    assert data["title"] == title
    return data


@then(parsers.parse("it has the sections {sections}"))
def has_sections(dashboard: dict, sections: str) -> None:
    rows = [p["title"] for p in dashboard["panels"] if p["type"] == "row"]
    assert rows == [s.strip() for s in re.split(r",| and ", sections)]


@then("every research number on it is one the insights service publishes")
def numbers_are_published(dashboard: dict) -> None:
    exprs = " ".join(t.get("expr", "") for p in dashboard["panels"] for t in p.get("targets", []))
    used = set(re.findall(r"\b(research_\w+)", exprs))
    exporter = (Path(__file__).resolve().parents[2] / "app/prometheus_exporter.py").read_text()
    published = set(re.findall(r'Gauge\(\s*"(\w+)"', exporter))
    assert used and used <= published, used - published
