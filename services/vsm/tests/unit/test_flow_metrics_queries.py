"""Flow metrics cost the same number of queries however many items were completed."""

from datetime import datetime, timedelta, timezone

import pytest
from app.database import get_db
from app.main import app
from app.models import Base, Stage, StageTransition, StageType, WorkItem, WorkItemType
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


def measure(items: int) -> tuple[int, dict]:
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    backlog = Stage(name="Backlog", order=1, type=StageType.BACKLOG)
    production = Stage(name="Production", order=2, type=StageType.PRODUCTION)
    session.add_all([backlog, production])
    session.flush()
    done = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=1)
    for n in range(items):
        item = WorkItem(title=f"i{n}", type=WorkItemType.TASK)
        session.add(item)
        session.flush()
        session.add(
            StageTransition(work_item_id=item.id, to_stage_id=backlog.id, timestamp=done - timedelta(hours=n + 1))
        )
        session.add(StageTransition(work_item_id=item.id, to_stage_id=production.id, timestamp=done))
    session.commit()
    count = 0

    def record(*_args) -> None:
        nonlocal count
        count += 1

    event.listen(engine, "before_cursor_execute", record)
    app.dependency_overrides[get_db] = lambda: session
    try:
        response = TestClient(app).get("/api/v1/metrics")
    finally:
        app.dependency_overrides.pop(get_db)
    assert response.status_code == 200, response.text
    return count, response.json()


def test_query_count_does_not_grow_with_completed_items() -> None:
    few, _ = measure(2)
    many, body = measure(20)
    assert many == few
    assert (body["throughput"], body["cycle_time_avg"]) == (20, 10.5)
    assert body["cycle_time_p50"] == pytest.approx(11.0)
