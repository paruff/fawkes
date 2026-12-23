"""tests/acceptance/member_journeys/grafana_dex.py against a fake Grafana and Dex on localhost (#3418).

The fake follows the real flow: Grafana's /login/generic_oauth redirects to Dex, Dex lists its connectors, the local
connector shows a login form, a right password redirects back to Grafana's callback, which sets grafana_session for a
user with a role and refuses (redirect to /login, no session) a user without one, as role_attribute_strict does.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

JOURNEYS = Path(__file__).resolve().parents[1] / "acceptance" / "member_journeys"
sys.path.insert(0, str(JOURNEYS))
_spec = importlib.util.spec_from_file_location("grafana_dex", JOURNEYS / "grafana_dex.py")
assert _spec is not None and _spec.loader is not None
grafana_dex = importlib.util.module_from_spec(_spec)
sys.modules["grafana_dex"] = grafana_dex
_spec.loader.exec_module(grafana_dex)

PASSWORDS = {"fawkes-test-developer@fawkes.test": "right", "fawkes-test-outsider@fawkes.test": "right"}
ROLES = {"fawkes-test-developer@fawkes.test": "Viewer"}
DORA = "ufawkesobs-dora-metrics"


class FakeGrafanaAndDex(BaseHTTPRequestHandler):
    user = ""

    def log_message(self, *args: object) -> None:
        pass

    def _send(self, code: int, body: str = "", headers: dict | None = None) -> None:
        self.send_response(code)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self) -> None:
        url = urlparse(self.path)
        cookie = self.headers.get("Cookie", "")
        session = next((c.split("=", 1)[1] for c in cookie.split("; ") if c.startswith("grafana_session=")), "")
        if url.path == "/login/generic_oauth" and "code=" not in url.query:
            self._send(302, headers={"Location": "/api/dex/auth?state=s1", "Set-Cookie": "oauth_state=s1; Path=/"})
        elif url.path == "/api/dex/auth":
            self._send(
                200,
                '<a href="/api/dex/auth/github?state=s1">GitHub</a><a href="/api/dex/auth/local?state=s1">Email</a>',
            )
        elif url.path == "/api/dex/auth/local":
            form = '<form method="post" action="/api/dex/auth/local/login?state=s1">'
            self._send(200, form + '<input name="login"><input name="password" type="password"></form>')
        elif url.path == "/login/generic_oauth":
            who = parse_qs(url.query)["code"][0]
            if who in ROLES and "oauth_state=s1" in cookie:
                self._send(302, headers={"Location": "/", "Set-Cookie": f"grafana_session={who}; Path=/"})
            else:
                self._send(302, headers={"Location": "/login"})
        elif url.path in ("/", "/login"):
            self._send(200, "<html>Grafana</html>")
        elif not session:
            self._send(401, "{}")
        elif url.path == "/api/user":
            self._send(200, json.dumps({"login": session, "email": session, "authLabels": ["Generic OAuth"]}))
        elif url.path == "/api/user/orgs":
            self._send(200, json.dumps([{"orgId": 1, "role": ROLES[session]}]))
        elif url.path == f"/api/dashboards/uid/{DORA}":
            meta = {"canSave": ROLES[session] != "Viewer", "canEdit": ROLES[session] != "Viewer"}
            self._send(200, json.dumps({"dashboard": {"uid": DORA}, "meta": meta}))
        else:
            self._send(404)

    def do_POST(self) -> None:
        form = parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
        login = form.get("login", [""])[0]
        if PASSWORDS.get(login) == form.get("password", [""])[0]:
            self._send(303, headers={"Location": f"/login/generic_oauth?code={login}&state=s1"})
        else:
            self._send(200, "<p>Invalid Email Address and password.</p>")


@pytest.fixture
def grafana():
    server = HTTPServer(("127.0.0.1", 0), FakeGrafanaAndDex)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_a_developer_signs_in_through_dex_as_a_viewer(grafana: str) -> None:
    session = grafana_dex.sign_in(grafana, "fawkes-test-developer@fawkes.test", "right")
    user = grafana_dex.user(session, grafana)
    assert user["email"] == "fawkes-test-developer@fawkes.test"
    assert grafana_dex.signed_in_through_oauth(user)
    assert grafana_dex.role(session, grafana) == "Viewer"


def test_a_viewer_can_read_the_dora_dashboard_but_not_save_it(grafana: str) -> None:
    session = grafana_dex.sign_in(grafana, "fawkes-test-developer@fawkes.test", "right")
    meta = grafana_dex.dashboard(session, grafana, DORA)["meta"]
    assert meta["canSave"] is False


def test_someone_without_a_role_is_refused(grafana: str) -> None:
    with pytest.raises(grafana_dex.SignInError, match="refused"):
        grafana_dex.sign_in(grafana, "fawkes-test-outsider@fawkes.test", "right")


def test_a_wrong_password_is_reported(grafana: str) -> None:
    with pytest.raises(grafana_dex.SignInError):
        grafana_dex.sign_in(grafana, "fawkes-test-developer@fawkes.test", "wrong")
