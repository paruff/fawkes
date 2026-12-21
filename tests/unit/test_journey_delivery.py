"""tests/acceptance/member_journeys/journey_delivery.py: the marker push against a fake GitHub, and the wait."""

from __future__ import annotations

import base64
import importlib.util
import json
import sys
import threading
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

MODULE = Path(__file__).resolve().parents[1] / "acceptance" / "member_journeys" / "journey_delivery.py"
_spec = importlib.util.spec_from_file_location("journey_delivery", MODULE)
assert _spec is not None and _spec.loader is not None
journey_delivery = importlib.util.module_from_spec(_spec)
sys.modules["journey_delivery"] = journey_delivery
_spec.loader.exec_module(journey_delivery)

PATH = "/repos/paruff/journey-probe/contents/.journey/last-run.txt"


class FakeGitHub(BaseHTTPRequestHandler):
    existing: str | None = None
    puts: list[dict] = []

    def log_message(self, *args: object) -> None:
        pass

    def _json(self, code: int, body: dict) -> None:
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self) -> None:
        assert self.headers["Authorization"] == "Bearer t"
        if self.path == PATH and FakeGitHub.existing:
            self._json(200, {"sha": FakeGitHub.existing})
        else:
            self._json(404, {"message": "Not Found"})

    def do_PUT(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakeGitHub.puts.append(body)
        self._json(201, {"commit": {"sha": "abc1234def"}})


@pytest.fixture
def api():
    FakeGitHub.puts = []
    server = HTTPServer(("127.0.0.1", 0), FakeGitHub)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


WHEN = datetime(2026, 12, 21, 3, 0, tzinfo=UTC)


def test_the_first_run_creates_the_marker_and_returns_the_commit(api: str) -> None:
    FakeGitHub.existing = None
    sha = journey_delivery.push_marker("paruff/journey-probe", "t", api=api, now=WHEN)
    assert sha == "abc1234def"
    (put,) = FakeGitHub.puts
    assert "sha" not in put
    assert base64.b64decode(put["content"]).decode() == "2026-12-21T03:00:00Z\n"
    assert put["message"] == "chore(journey): nightly member journey run 2026-12-21T03:00:00Z"


def test_a_later_run_updates_the_marker_in_place(api: str) -> None:
    FakeGitHub.existing = "blob123"
    journey_delivery.push_marker("paruff/journey-probe", "t", api=api, now=WHEN)
    assert FakeGitHub.puts[0]["sha"] == "blob123"


def test_wait_for_stops_as_soon_as_the_check_passes() -> None:
    answers = iter([False, False, True])
    naps: list[float] = []
    assert journey_delivery.wait_for(lambda: next(answers), timeout=600, interval=60, sleep=naps.append)
    assert naps == [60, 60]


def test_wait_for_gives_up_at_the_timeout() -> None:
    naps: list[float] = []
    assert not journey_delivery.wait_for(lambda: False, timeout=0, interval=60, sleep=naps.append)
    assert naps == []
