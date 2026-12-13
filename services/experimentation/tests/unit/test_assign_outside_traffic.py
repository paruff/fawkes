"""Being outside the traffic share is a normal answer; an unknown experiment is an error."""

from fastapi.testclient import TestClient

from .test_api import AUTH, BODY, client


def test_a_user_outside_the_traffic_share_gets_no_variant(client: TestClient) -> None:
    body = BODY | {"traffic_allocation": 0.0}
    experiment_id = client.post("/api/v1/experiments", json=body, headers=AUTH).json()["id"]
    assert client.post(f"/api/v1/experiments/{experiment_id}/start", headers=AUTH).status_code == 200
    response = client.post(f"/api/v1/experiments/{experiment_id}/assign", params={"user_id": "u1"})
    assert response.status_code == 200, response.text
    assert response.json() == {
        "experiment_id": experiment_id,
        "user_id": "u1",
        "variant": None,
        "assigned_at": None,
    }


def test_an_unknown_experiment_is_still_404(client: TestClient) -> None:
    assert client.post("/api/v1/experiments/missing/assign", params={"user_id": "u1"}).status_code == 404
