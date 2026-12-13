"""Pulse answers reach space-metrics with its bearer token."""

import httpx
import pytest
from integrations import space_metrics


@pytest.mark.parametrize(("token", "header"), [("s3cret", "Bearer s3cret"), (None, None)])
async def test_pulse_survey_is_sent_with_the_token(monkeypatch, token, header):
    sent: list[httpx.Request] = []

    def accept(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json={"status": "success"})

    real = httpx.AsyncClient
    monkeypatch.setattr(
        space_metrics.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(accept), **kw)
    )
    monkeypatch.setattr(space_metrics.settings, "space_metrics_token", token)

    assert await space_metrics.space_metrics_client.submit_pulse_survey({"flow_state_days": 3})
    assert [r.headers.get("Authorization") for r in sent] == [header]
