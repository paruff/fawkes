"""HTTP surface: admin-gated writes, open reads, 404 mapping, and a full create-to-stats flow."""

from unittest.mock import MagicMock

import pytest
from app.database import Base, get_db
from app.main import app
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

AUTH = {"Authorization": "Bearer s3cret"}
BODY = {
    "name": "checkout-button",
    "description": "Bigger button",
    "hypothesis": "Converts better",
    "variants": [{"name": "control", "allocation": 0.5}, {"name": "treatment", "allocation": 0.5}],
    "metrics": ["conversion"],
}


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("ADMIN_TOKEN", "s3cret")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)

    def override_db():
        session = factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_db
    app.state.metrics_collector = MagicMock()
    yield TestClient(app)
    app.dependency_overrides.clear()


def make(client: TestClient, start: bool = True) -> str:
    experiment_id = client.post("/api/v1/experiments", json=BODY, headers=AUTH).json()["id"]
    if start:
        assert client.post(f"/api/v1/experiments/{experiment_id}/start", headers=AUTH).status_code == 200
    return experiment_id


def test_health_is_open(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "healthy", "service": "experimentation"}


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/api/v1/experiments"),
        ("put", "/api/v1/experiments/x"),
        ("delete", "/api/v1/experiments/x"),
        ("post", "/api/v1/experiments/x/start"),
        ("post", "/api/v1/experiments/x/stop"),
    ],
)
def test_writes_need_the_admin_token(client: TestClient, method: str, path: str) -> None:
    body = {"json": BODY} if method in ("post", "put") and path.endswith("experiments") else {}
    assert getattr(client, method)(path, **body).status_code == 401
    assert getattr(client, method)(path, headers={"Authorization": "Bearer wrong"}, **body).status_code == 401


def test_admin_is_unavailable_when_no_token_is_configured(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ADMIN_TOKEN")
    assert client.post("/api/v1/experiments", json=BODY, headers=AUTH).status_code == 503


def test_reads_are_open_and_missing_ones_are_404(client: TestClient) -> None:
    experiment_id = make(client, start=False)
    assert client.get(f"/api/v1/experiments/{experiment_id}").json()["name"] == "checkout-button"
    assert client.get("/api/v1/experiments").json()["total"] == 1
    assert client.get("/api/v1/experiments", params={"status": "running"}).json()["total"] == 0
    assert client.get("/api/v1/experiments/missing").status_code == 404
    assert client.get("/api/v1/experiments/missing/stats").status_code == 404


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("put", "/api/v1/experiments/missing"),
        ("delete", "/api/v1/experiments/missing"),
        ("post", "/api/v1/experiments/missing/start"),
        ("post", "/api/v1/experiments/missing/stop"),
    ],
)
def test_admin_actions_on_a_missing_experiment_are_404(client: TestClient, method: str, path: str) -> None:
    kwargs = {"json": {"description": "x"}} if method == "put" else {}
    assert getattr(client, method)(path, headers=AUTH, **kwargs).status_code == 404


def test_update_and_delete(client: TestClient) -> None:
    experiment_id = make(client, start=False)
    updated = client.put(f"/api/v1/experiments/{experiment_id}", json={"description": "new"}, headers=AUTH)
    assert updated.json()["description"] == "new"
    assert client.delete(f"/api/v1/experiments/{experiment_id}", headers=AUTH).status_code == 200
    assert client.get(f"/api/v1/experiments/{experiment_id}").status_code == 404


def test_assign_track_and_stats_flow(client: TestClient) -> None:
    experiment_id = make(client)
    assigned = client.post(f"/api/v1/experiments/{experiment_id}/assign", params={"user_id": "u1"})
    assert assigned.status_code == 200 and assigned.json()["variant"] in {"control", "treatment"}
    tracked = client.post(
        f"/api/v1/experiments/{experiment_id}/track", params={"user_id": "u1", "event_name": "conversion"}
    )
    assert tracked.status_code == 200
    stats = client.get(f"/api/v1/experiments/{experiment_id}/stats").json()
    assert stats["total_conversions"] == 1 and stats["control_variant"] == "control"
    stopped = client.post(f"/api/v1/experiments/{experiment_id}/stop", headers=AUTH)
    assert stopped.json()["status"] == "stopped"


def test_assign_to_a_draft_is_404(client: TestClient) -> None:
    experiment_id = make(client, start=False)
    assert client.post(f"/api/v1/experiments/{experiment_id}/assign", params={"user_id": "u1"}).status_code == 404


def test_tracking_without_an_assignment_is_404(client: TestClient) -> None:
    experiment_id = make(client)
    response = client.post(
        f"/api/v1/experiments/{experiment_id}/track", params={"user_id": "stranger", "event_name": "conversion"}
    )
    assert response.status_code == 404
