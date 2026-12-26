"""Sign in to Argo CD through Dex's local test login, the way a person does, without a browser.

The dev clusters' Dex keeps three local users (developer, approver, outsider; scripts/store-secrets.sh). Argo CD's
/auth/login sends the browser to Dex; Dex shows a connector list when it has more than one connector, then the
local login form; posting it sends the browser back to Argo CD, which sets the argocd.token cookie. requests
follows the same redirects and keeps the cookies, so the test meets the same pages and the same RBAC as a person.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser
from urllib.parse import urljoin

import requests

TIMEOUT = 20
# As a browser sends. Without it Argo CD answers 404 for its UI, where the sign-in redirects end.
HTML = {"Accept": "text/html"}


class SignInError(RuntimeError):
    """The sign-in did not reach a signed-in Argo CD session."""


@dataclass
class _Form:
    action: str
    method: str
    inputs: set[str] = field(default_factory=set)


class _Page(HTMLParser):
    """The links and forms of one HTML page."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.forms: list[_Form] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "form":
            self.forms.append(_Form(a.get("action", ""), a.get("method", "get").lower()))
        elif tag == "input" and self.forms and a.get("name"):
            self.forms[-1].inputs.add(a["name"])

    def password_form(self) -> _Form | None:
        return next((f for f in self.forms if {"login", "password"} <= f.inputs), None)


def _parse(html: str) -> _Page:
    page = _Page()
    page.feed(html)
    return page


def signed_in(session: requests.Session) -> bool:
    """Argo CD keeps its session in argocd.token, split into argocd.token-N when it is long."""
    return any(c.name.startswith("argocd.token") for c in session.cookies)


def sign_in(base_url: str, login: str, password: str, session: requests.Session | None = None) -> requests.Session:
    """A session signed in to Argo CD at base_url as the Dex local user login (an email address)."""
    s = session or requests.Session()
    base = base_url.rstrip("/")
    r = s.get(f"{base}/auth/login", params={"return_url": f"{base}/applications"}, headers=HTML, timeout=TIMEOUT)
    r.raise_for_status()
    page = _parse(r.text)
    form = page.password_form()
    if form is None:
        local = next((href for href in page.links if "/auth/local" in href), None)
        if local is None:
            raise SignInError(f"Dex at {r.url} offers no local login, so the test users are not configured")
        r = s.get(urljoin(r.url, local), headers=HTML, timeout=TIMEOUT)
        r.raise_for_status()
        form = _parse(r.text).password_form()
    if form is None:
        raise SignInError(f"no login form at {r.url}")
    credentials = {"login": login, "password": password}
    r = s.post(urljoin(r.url, form.action or r.url), data=credentials, headers=HTML, timeout=TIMEOUT)
    r.raise_for_status()
    if not signed_in(s):
        raise SignInError(f"Argo CD set no session for {login}: Dex refused the password or Argo CD refused the login")
    return s


def userinfo(session: requests.Session, base_url: str) -> dict:
    """Who Argo CD says is signed in (loggedIn, username, iss, groups)."""
    r = session.get(f"{base_url.rstrip('/')}/api/v1/session/userinfo", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def can_i(session: requests.Session, base_url: str, action: str, project: str, app: str) -> bool:
    """Argo CD's own RBAC answer for action on project/app, as `argocd account can-i` asks it."""
    url = f"{base_url.rstrip('/')}/api/v1/account/can-i/applications/{action}/{project}/{app}"
    r = session.get(url, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json().get("value") == "yes"


def applications(session: requests.Session, base_url: str) -> list[dict]:
    """The Applications this session may see."""
    r = session.get(f"{base_url.rstrip('/')}/api/v1/applications", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json().get("items") or []
