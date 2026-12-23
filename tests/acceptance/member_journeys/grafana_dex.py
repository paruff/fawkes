"""Sign in to Grafana through Dex's local test login, the way a person does, without a browser (#3418).

Grafana signs people in through Argo CD's Dex (auth.generic_oauth). /login/generic_oauth sends the browser to Dex,
which shows its connectors, then the local login form; posting it sends the browser back to Grafana, which sets the
grafana_session cookie for someone with a role. Someone without one is sent back to /login with no session, because
role_attribute_strict refuses them. requests follows the same redirects and keeps the cookies.
"""

from __future__ import annotations

from urllib.parse import urljoin

import requests
from argocd_dex import TIMEOUT, SignInError, _parse

__all__ = ["SignInError", "dashboard", "role", "sign_in", "signed_in_through_oauth", "user"]


def _has_session(session: requests.Session) -> bool:
    return any(c.name == "grafana_session" for c in session.cookies)


def sign_in(base_url: str, login: str, password: str, session: requests.Session | None = None) -> requests.Session:
    """A session signed in to Grafana at base_url as the Dex local user login (an email address)."""
    s = session or requests.Session()
    base = base_url.rstrip("/")
    r = s.get(f"{base}/login/generic_oauth", timeout=TIMEOUT)
    r.raise_for_status()
    page = _parse(r.text)
    form = page.password_form()
    if form is None:
        local = next((href for href in page.links if "/auth/local" in href), None)
        if local is None:
            raise SignInError(f"Dex at {r.url} offers no local login, so the test users are not configured")
        r = s.get(urljoin(r.url, local), timeout=TIMEOUT)
        r.raise_for_status()
        form = _parse(r.text).password_form()
    if form is None:
        raise SignInError(f"no login form at {r.url}")
    r = s.post(urljoin(r.url, form.action or r.url), data={"login": login, "password": password}, timeout=TIMEOUT)
    r.raise_for_status()
    if not _has_session(s):
        if "/login/generic_oauth" in " ".join(h.url for h in r.history):
            raise SignInError(f"Grafana refused {login}: no role for this user")
        raise SignInError(f"Dex refused the password for {login}")
    return s


def user(session: requests.Session, base_url: str) -> dict:
    """Who Grafana says is signed in (login, email, authLabels)."""
    r = session.get(f"{base_url.rstrip('/')}/api/user", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def signed_in_through_oauth(info: dict) -> bool:
    """The session came from the OAuth sign-in (Dex), not Grafana's own password form."""
    return any("OAuth" in label for label in info.get("authLabels") or [])


def role(session: requests.Session, base_url: str) -> str | None:
    """The signed-in user's role in the main organisation, or None."""
    r = session.get(f"{base_url.rstrip('/')}/api/user/orgs", timeout=TIMEOUT)
    r.raise_for_status()
    return next((o["role"] for o in r.json() if o.get("orgId") == 1), None)


def dashboard(session: requests.Session, base_url: str, uid: str) -> dict:
    """A dashboard and its meta (canSave, canEdit) as the signed-in user sees it; reading changes nothing."""
    r = session.get(f"{base_url.rstrip('/')}/api/dashboards/uid/{uid}", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()
