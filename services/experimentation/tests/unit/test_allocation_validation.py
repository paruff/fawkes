"""Allocations that do not sum to 1 are the caller's error."""

from fastapi.testclient import TestClient

from .test_api import AUTH, BODY, client


def test_bad_allocations_are_422_with_the_reason(client: TestClient) -> None:
    variants = [{"name": "control", "allocation": 0.5}, {"name": "treatment", "allocation": 0.2}]
    response = client.post("/api/v1/experiments", json=BODY | {"variants": variants}, headers=AUTH)
    assert response.status_code == 422, response.text
    assert "sum to 1" in response.text
    assert client.get("/api/v1/experiments").json()["total"] == 0
