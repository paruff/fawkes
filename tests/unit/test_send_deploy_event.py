"""A deploy event from a pipeline Fawkes doesn't run reaches Prometheus (#3179, task 2).

scripts/send-deploy-event.py sends one CDEvents service.deployed as an OTLP/HTTP metric data point (a delta of 1),
then waits for the counter to appear in Prometheus. Here it runs against a fake collector and a fake Prometheus.
"""

import importlib.util
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("send_deploy_event", ROOT / "scripts" / "send-deploy-event.py")
assert SPEC is not None and SPEC.loader is not None
sde = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sde)


def attrs(items: list[dict]) -> dict:
    return {a["key"]: a["value"]["stringValue"] for a in items}


def test_the_body_is_one_delta_of_one_with_the_event_fields() -> None:
    body = sde.body("cdevents-check", "test", "success", now_ns=2_000_000_000)
    resource = body["resourceMetrics"][0]["resource"]
    assert attrs(resource["attributes"]) == {"service.name": "cdevents-sender"}
    metric = body["resourceMetrics"][0]["scopeMetrics"][0]["metrics"][0]
    assert metric["name"] == "cdevents.service.deployed"
    assert metric["sum"]["aggregationTemporality"] == 1  # delta
    assert metric["sum"]["isMonotonic"] is True
    (point,) = metric["sum"]["dataPoints"]
    assert point["asInt"] == "1"
    assert int(point["startTimeUnixNano"]) < int(point["timeUnixNano"]) == 2_000_000_000
    assert attrs(point["attributes"]) == {"service": "cdevents-check", "environment": "test", "outcome": "success"}


def test_the_sender_never_names_a_host() -> None:
    # Each collector pod labels its own counter with its host.name; a sender's would merge two pods' counters.
    assert "host.name" not in json.dumps(sde.body("a", "test", "success", now_ns=1))


@pytest.mark.parametrize("environment", ["production", "prod"])
def test_refuses_to_count_a_check_as_a_production_deploy(environment: str) -> None:
    with pytest.raises(SystemExit) as exit_info:
        sde.main(["--service", "cdevents-check", "--environment", environment, "--endpoint", "http://x", "--print"])
    assert exit_info.value.code == 2


class Fakes:
    def __init__(self, appears_after: int) -> None:
        self.posts: list[dict] = []
        self.queries: list[str] = []
        self.appears_after = appears_after


@pytest.fixture
def fakes():
    state = Fakes(appears_after=2)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:
            pass

        def do_POST(self) -> None:
            assert self.path == "/v1/metrics"
            assert self.headers["Content-Type"] == "application/json"
            state.posts.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"{}")

        def do_GET(self) -> None:
            url = urlparse(self.path)
            assert url.path == "/api/v1/query"
            state.queries.append(parse_qs(url.query)["query"][0])
            found = len(state.queries) >= state.appears_after
            result = [{"metric": {}, "value": [0, "1"]}] if found else []
            payload = json.dumps({"status": "success", "data": {"resultType": "vector", "result": result}})
            self.send_response(200)
            self.end_headers()
            self.wfile.write(payload.encode())

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    state.url = f"http://127.0.0.1:{server.server_port}"
    yield state
    server.shutdown()


def test_sends_once_then_waits_for_the_counter(fakes, capsys) -> None:
    code = sde.main(
        [
            "--service",
            "cdevents-check",
            "--environment",
            "test",
            "--endpoint",
            fakes.url,
            "--prometheus",
            fakes.url,
            "--timeout",
            "5",
            "--interval",
            "0.01",
        ]
    )
    assert code == 0
    assert len(fakes.posts) == 1
    assert fakes.queries[-1] == 'cdevents_service_deployed_total{service="cdevents-check",environment="test"}'
    assert "reached Prometheus" in capsys.readouterr().out


def test_fails_when_the_counter_never_appears(fakes, capsys) -> None:
    fakes.appears_after = 10_000
    code = sde.main(
        [
            "--service",
            "cdevents-check",
            "--environment",
            "test",
            "--endpoint",
            fakes.url,
            "--prometheus",
            fakes.url,
            "--timeout",
            "0.2",
            "--interval",
            "0.01",
        ]
    )
    assert code == 1
    assert "not in Prometheus" in capsys.readouterr().err
