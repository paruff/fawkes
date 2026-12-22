"""scripts/check-alert-delivery.py proves a test alert leaves Alertmanager for Slack and resolves (#3486, task 5).

Each test runs the script against a fake Alertmanager that counts Slack notifications the way the real
one does (alertmanager_notifications_total and alertmanager_notifications_failed_total, integration="slack").
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check-alert-delivery.py"


class FakeAlertmanager:
    """Sends (or fails, or drops) one Slack notification for each firing or resolving post of the test alert."""

    def __init__(self, outcome: str) -> None:
        self.outcome = outcome  # "deliver", "fail" or "drop"
        self.sent = 5.0  # real counters start above zero
        self.failed = 1.0
        self.posts: list[list[dict]] = []
        handler = self._handler()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def _handler(self) -> type[BaseHTTPRequestHandler]:
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args: object) -> None:
                return

            def do_GET(self) -> None:
                if self.path != "/metrics":
                    self.send_error(404)
                    return
                body = (
                    "# TYPE alertmanager_notifications_total counter\n"
                    f'alertmanager_notifications_total{{integration="slack",receiver_name="platform-team"}} {fake.sent}\n'
                    'alertmanager_notifications_total{integration="slack",receiver_name="platform-oncall"} 2\n'
                    'alertmanager_notifications_total{integration="email",receiver_name="x"} 9\n'
                    f'alertmanager_notifications_failed_total{{integration="slack",reason="other",receiver_name="platform-team"}} {fake.failed}\n'
                    'alertmanager_notifications_failed_total{integration="email",reason="other",receiver_name="x"} 3\n'
                ).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self) -> None:
                if self.path != "/api/v2/alerts":
                    self.send_error(404)
                    return
                length = int(self.headers.get("Content-Length", "0"))
                fake.posts.append(json.loads(self.rfile.read(length)))
                if fake.outcome == "deliver":
                    fake.sent += 1
                elif fake.outcome == "fail":
                    fake.failed += 1
                self.send_response(200)
                self.end_headers()

        return Handler

    def close(self) -> None:
        self.server.shutdown()


def _run(fake: FakeAlertmanager, tmp: Path) -> tuple[subprocess.CompletedProcess[str], Path]:
    junit = tmp / "alerts.xml"
    args = [
        sys.executable, str(SCRIPT),
        "--url", fake.url,
        "--run-id", "test-run-1",
        "--timeout", "2",
        "--poll", "0.05",
        "--junit", str(junit),
    ]  # fmt: skip
    return subprocess.run(args, capture_output=True, text=True, check=False, timeout=30), junit


@pytest.fixture
def fake(request: pytest.FixtureRequest):
    am = FakeAlertmanager(request.param)
    yield am
    am.close()


def _cases(junit: Path) -> dict[str, bool]:
    """Test case name to whether it passed."""
    root = ET.parse(junit).getroot()
    return {c.get("name", ""): c.find("failure") is None for c in root.iter("testcase")}


@pytest.mark.parametrize("fake", ["deliver"], indirect=True)
def test_delivered_alert_passes_and_is_resolved(fake: FakeAlertmanager, tmp_path: Path) -> None:
    run, junit = _run(fake, tmp_path)
    assert run.returncode == 0, run.stdout + run.stderr
    assert _cases(junit) == {"test alert reaches Slack": True, "test alert resolves in Slack": True}
    fired, resolved = fake.posts
    labels = fired[0]["labels"]
    assert labels["test"] == "true"
    assert labels["severity"] == "warning"  # routes to platform-team, #platform-alerts (D4)
    assert labels["run_id"] == "test-run-1"
    assert resolved[0]["labels"] == labels
    assert resolved[0]["endsAt"] < fired[0]["endsAt"]  # resolving moves endsAt to now


@pytest.mark.parametrize("fake", ["fail"], indirect=True)
def test_failed_slack_notification_fails_the_check(fake: FakeAlertmanager, tmp_path: Path) -> None:
    run, junit = _run(fake, tmp_path)
    assert run.returncode == 1
    assert _cases(junit)["test alert reaches Slack"] is False
    assert "failed" in run.stdout
    assert len(fake.posts) == 2  # the alert is still resolved


@pytest.mark.parametrize("fake", ["drop"], indirect=True)
def test_no_notification_times_out_and_still_resolves(fake: FakeAlertmanager, tmp_path: Path) -> None:
    run, junit = _run(fake, tmp_path)
    assert run.returncode == 1
    assert _cases(junit)["test alert reaches Slack"] is False
    assert "no Slack notification" in run.stdout
    assert len(fake.posts) == 2


def test_unreachable_alertmanager_fails_with_a_report(tmp_path: Path) -> None:
    junit = tmp_path / "alerts.xml"
    args = [
        sys.executable,
        str(SCRIPT),
        "--url",
        "http://127.0.0.1:9",
        "--run-id",
        "r",
        "--timeout",
        "1",
        "--poll",
        "0.05",
        "--junit",
        str(junit),
    ]
    run = subprocess.run(args, capture_output=True, text=True, check=False, timeout=30)
    assert run.returncode == 1
    assert _cases(junit) == {"test alert reaches Slack": False, "test alert resolves in Slack": False}
