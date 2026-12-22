"""The promotion steps of self_serve_delivery.feature against a fake GitHub (journey_delivery.py).

The golden-path pipeline opens promote-prod/<short sha> in the service's GitOps repository and never merges it (#3461).
The journey finds that PR and checks that only an approver can merge it: a code-owner review rule on main, CODEOWNERS
naming overlays/prod, and GitHub reporting the PR as blocked.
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

MODULE = Path(__file__).resolve().parents[1] / "acceptance" / "member_journeys" / "journey_delivery.py"
_spec = importlib.util.spec_from_file_location("journey_delivery", MODULE)
assert _spec is not None and _spec.loader is not None
journey_delivery = importlib.util.module_from_spec(_spec)
sys.modules["journey_delivery"] = journey_delivery
_spec.loader.exec_module(journey_delivery)

REPO = "uFawkes/journey-probe-gitops"


class FakeGitHub(BaseHTTPRequestHandler):
    prs: list[dict] = []
    rules: list[dict] = []
    codeowners: str | None = None
    mergeable_state = "blocked"

    def log_message(self, *args: object) -> None:
        pass

    def _send(self, code: int, body: object) -> None:
        self.send_response(code)
        raw = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        url = urlparse(self.path)
        if url.path == f"/repos/{REPO}/pulls":
            query = parse_qs(url.query)
            assert query["state"] == ["open"]
            head = query["head"][0]
            self._send(200, [p for p in FakeGitHub.prs if f"uFawkes:{p['head']['ref']}" == head])
        elif url.path == f"/repos/{REPO}/pulls/7":
            self._send(200, {"number": 7, "mergeable_state": FakeGitHub.mergeable_state})
        elif url.path == f"/repos/{REPO}/rules/branches/main":
            self._send(200, FakeGitHub.rules)
        elif url.path == f"/repos/{REPO}/contents/.github/CODEOWNERS":
            if FakeGitHub.codeowners is None:
                self._send(404, {"message": "Not Found"})
            else:
                self._send(200, FakeGitHub.codeowners)
        else:
            self._send(404, {"message": "Not Found"})


CODE_OWNER_RULE = {"type": "pull_request", "parameters": {"require_code_owner_review": True}}


@pytest.fixture
def api():
    FakeGitHub.prs = [{"number": 7, "head": {"ref": "promote-prod/abc1234"}}]
    FakeGitHub.rules = [CODE_OWNER_RULE]
    FakeGitHub.codeowners = "/overlays/prod/ @uFawkes/approvers\n"
    FakeGitHub.mergeable_state = "blocked"
    server = HTTPServer(("127.0.0.1", 0), FakeGitHub)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def test_the_promotion_pr_for_the_commit_is_found_by_its_short_sha(api: str) -> None:
    pr = journey_delivery.promotion_pr(REPO, "abc1234def5678", api=api)
    assert pr is not None and pr["number"] == 7


def test_no_promotion_pr_for_another_commit(api: str) -> None:
    assert journey_delivery.promotion_pr(REPO, "fff0000aaa", api=api) is None


def test_an_approver_is_required_when_the_rule_codeowners_and_github_agree(api: str) -> None:
    assert journey_delivery.approver_required(REPO, 7, api=api) == (True, "")


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"rules": []}, "main has no rule requiring a code-owner review"),
        ({"codeowners": None}, "CODEOWNERS does not name /overlays/prod/"),
        ({"codeowners": "* @paruff\n"}, "CODEOWNERS does not name /overlays/prod/"),
        ({"mergeable_state": "clean"}, "GitHub would let it merge now (clean)"),
    ],
)
def test_each_missing_guard_is_named(api: str, change: dict, reason: str) -> None:
    for key, value in change.items():
        setattr(FakeGitHub, key, value)
    assert journey_delivery.approver_required(REPO, 7, api=api) == (False, reason)
