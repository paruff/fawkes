"""tests/acceptance/member_journeys/argocd_dex.py against a fake Argo CD and Dex on localhost.

The fake follows the real flow: /auth/login redirects to Dex, Dex lists its connectors, the local connector shows
a login form, a right password redirects back to Argo CD's callback, which sets argocd.token.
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

MODULE = Path(__file__).resolve().parents[1] / "acceptance" / "member_journeys" / "argocd_dex.py"
_spec = importlib.util.spec_from_file_location("argocd_dex", MODULE)
assert _spec is not None and _spec.loader is not None
argocd_dex = importlib.util.module_from_spec(_spec)
sys.modules["argocd_dex"] = argocd_dex
_spec.loader.exec_module(argocd_dex)

USER, PASSWORD = "fawkes-test-developer@fawkes.test", "right"
CAN = {"golden-paths-staging/python-fawkes-path-staging"}


class FakeArgoAndDex(BaseHTTPRequestHandler):
    def log_message(self, *args: object) -> None:  # keep test output quiet
        pass

    def _send(self, code: int, body: str = "", headers: dict | None = None) -> None:
        self.send_response(code)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        signed_in = "argocd.token=" in self.headers.get("Cookie", "")
        if path == "/auth/login":
            self._send(
                303, headers={"Location": "/api/dex/auth?state=s1", "Set-Cookie": "argocd.oauthstate=s1; Path=/"}
            )
        elif path == "/api/dex/auth":
            links = '<a href="/api/dex/auth/github?state=s1">GitHub</a><a href="/api/dex/auth/local?state=s1">Email</a>'
            self._send(200, links)
        elif path == "/api/dex/auth/local":
            form = '<form method="post" action="/api/dex/auth/local/login?state=s1">'
            self._send(200, form + '<input name="login"><input name="password" type="password"></form>')
        elif path == "/auth/callback":
            ok = "argocd.oauthstate=s1" in self.headers.get("Cookie", "")
            self._send(303, headers={"Location": "/applications", "Set-Cookie": "argocd.token=t; Path=/"} if ok else {})
        elif path == "/applications":
            # Argo CD serves its UI only to a client that asks for HTML, and answers anyone else 404.
            wants_html = "text/html" in self.headers.get("Accept", "")
            self._send(200, "<html>Argo CD</html>") if wants_html else self._send(404, "404 page not found")
        elif not signed_in:
            self._send(401, "{}")
        elif path == "/api/v1/session/userinfo":
            self._send(200, json.dumps({"loggedIn": True, "username": USER, "iss": "https://argocd.test/api/dex"}))
        elif path.startswith("/api/v1/account/can-i/applications/sync/"):
            obj = path.removeprefix("/api/v1/account/can-i/applications/sync/")
            self._send(200, json.dumps({"value": "yes" if obj in CAN else "no"}))
        elif path == "/api/v1/applications":
            self._send(200, json.dumps({"items": None}))
        else:
            self._send(404)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode())
        if form.get("login") == [USER] and form.get("password") == [PASSWORD]:
            self._send(303, headers={"Location": "/auth/callback?code=c&state=s1"})
        else:
            self._send(200, "<p>Invalid Email Address and password.</p>")


@pytest.fixture
def base_url():
    server = HTTPServer(("127.0.0.1", 0), FakeArgoAndDex)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def test_the_local_login_reaches_a_signed_in_argo_cd_session(base_url: str) -> None:
    session = argocd_dex.sign_in(base_url, USER, PASSWORD)
    info = argocd_dex.userinfo(session, base_url)
    assert info["loggedIn"] is True
    assert info["username"] == USER


def test_a_wrong_password_is_reported_not_signed_in(base_url: str) -> None:
    with pytest.raises(argocd_dex.SignInError, match="set no session"):
        argocd_dex.sign_in(base_url, USER, "wrong")


def test_can_i_returns_argo_cds_rbac_answer(base_url: str) -> None:
    session = argocd_dex.sign_in(base_url, USER, PASSWORD)
    assert argocd_dex.can_i(session, base_url, "sync", "golden-paths-staging", "python-fawkes-path-staging") is True
    assert argocd_dex.can_i(session, base_url, "sync", "golden-paths-prod", "python-fawkes-path-prod") is False


def test_no_visible_applications_is_an_empty_list(base_url: str) -> None:
    session = argocd_dex.sign_in(base_url, USER, PASSWORD)
    assert argocd_dex.applications(session, base_url) == []
