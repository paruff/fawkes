"""NASA-TLX analytics follow the stored assessments, against a real PostgreSQL."""

from datetime import datetime, timezone

import pytest
from app import database, main
from app.models import NASATLXAssessment
from fastapi.testclient import TestClient
from sqlalchemy import event

DIMENSIONS = ["mental_demand", "physical_demand", "temporal_demand", "performance", "effort", "frustration"]


@pytest.fixture(autouse=True)
def sessions_as_in_production(client: TestClient) -> None:
    database.async_session_factory.configure(expire_on_commit=False)  # as in app/database.py


def submit(client: TestClient, value: int, task_type: str = "deploy") -> None:
    body = dict.fromkeys(DIMENSIONS, value) | {"task_type": task_type}
    assert client.post("/api/v1/nasa-tlx/submit", params={"user_id": "u"}, json=body).status_code == 200


def analytics(client: TestClient, **params) -> list[dict]:
    response = client.get("/api/v1/nasa-tlx/analytics", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def test_analytics_include_assessments_submitted_after_the_first_read(client: TestClient) -> None:
    submit(client, 20)
    assert [row["response_count"] for row in analytics(client)] == [1]
    submit(client, 40)
    [row] = analytics(client)
    assert (row["response_count"], row["avg_mental_demand"]) == (2, 30.0)


def test_trends_do_not_depend_on_analytics_being_read_first(client: TestClient) -> None:
    submit(client, 20)
    [trend] = client.get("/api/v1/nasa-tlx/trends").json()
    assert (trend["task_type"], trend["response_counts"]) == ("deploy", [1])


def test_the_window_reaches_into_last_year(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    class January(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 1, 8, tzinfo=timezone.utc)

    async def december() -> None:
        async with main.get_db_session() as session:
            session.add(
                NASATLXAssessment(
                    user_id="u",
                    task_type="deploy",
                    overall_workload=50,
                    submitted_at=datetime(2025, 12, 20),
                    **dict.fromkeys(DIMENSIONS, 50),
                )
            )

    client.portal.call(december)
    monkeypatch.setattr(main, "datetime", January)
    [row] = analytics(client, weeks=4)
    assert (row["year"], row["week"], row["response_count"]) == (2025, 51, 1)


def test_task_type_stats_take_one_query(client: TestClient) -> None:
    for task_type in ("a", "b", "c"):
        submit(client, 50, task_type)
    selects: list[str] = []

    def record(_conn, _cursor, statement, *_args) -> None:
        if "nasa_tlx_assessments" in statement:
            selects.append(statement)

    event.listen(database.engine.sync_engine, "before_cursor_execute", record)
    assert len(client.get("/api/v1/nasa-tlx/task-types").json()) == 3
    assert len(selects) == 1
