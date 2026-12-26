"""Steps for sign_in.feature (AC-BETA-04) against a dev cluster's Argo CD, signed in through Dex's test login.

Who is signed in comes from the shared steps in conftest.py.

Runs only when the cluster settings are in the environment; the nightly job reads the test users' passwords from
the cluster and never prints them:
    FAWKES_ARGOCD_URL, FAWKES_DEX_DEVELOPER_PASSWORD, FAWKES_DEX_APPROVER_PASSWORD, FAWKES_DEX_OUTSIDER_PASSWORD,
    and FAWKES_GRAFANA_URL for the Grafana steps (Grafana signs in through the same Dex, #3418).

"Argo CD accepts the sync" is Argo CD's own RBAC answer (`argocd account can-i sync`), so a run changes nothing.
Backstage does not sign in through Dex yet (#3463), so its step skips and the feature keeps @wip. The Grafana steps
skip where FAWKES_GRAFANA_URL is not set.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from parse import with_pattern
from pytest_bdd import parsers, scenarios, then, when

sys.path.insert(0, str(Path(__file__).parent))
import argocd_dex
import grafana_dex

PROJECTS = {"staging": "golden-paths-staging", "production": "golden-paths-prod"}
APP_SUFFIX = {"staging": "staging", "production": "prod"}
NOT_ON_DEX = "{} does not sign in through Dex on the dev clusters yet"
NO_GRAFANA = "FAWKES_GRAFANA_URL is not set: the Grafana steps run on AKS only for now (#3418 question 3)"
DORA_DASHBOARD = "ufawkesobs-dora-metrics"  # platform/apps/grafana-dashboards/dora-metrics-dashboard-configmap.yaml


def _grafana(ctx: dict):
    """A Grafana session for the signed-in member, through Dex; skips where Grafana isn't reachable."""
    url = os.environ.get("FAWKES_GRAFANA_URL", "").rstrip("/")
    if not url:
        pytest.skip(NO_GRAFANA)
    ctx["grafana_url"] = url
    return grafana_dex.sign_in(url, ctx["email"], ctx["password"])


pytestmark = pytest.mark.skipif(not os.environ.get("FAWKES_ARGOCD_URL"), reason="no dev cluster configured")

scenarios("sign_in.feature")


@with_pattern(r"Backstage|Argo CD|Grafana")
def _front_door(text: str) -> str:
    """Only these names: a plain {front_door} also matched the DORA dashboard step below, which then skipped."""
    return text


@when(parsers.parse("I open {front_door:FrontDoor}", extra_types={"FrontDoor": _front_door}))
def open_front_door(ctx: dict, front_door: str) -> None:
    if front_door == "Grafana":
        session = _grafana(ctx)
        info = grafana_dex.user(session, ctx["grafana_url"])
        # The same shape as Argo CD's userinfo, so the two steps below read both.
        ctx["userinfo"] = {
            "loggedIn": True,
            "username": info.get("login"),
            "email": info.get("email"),
            "iss": "/api/dex" if grafana_dex.signed_in_through_oauth(info) else "",
        }
        return
    if front_door != "Argo CD":
        pytest.skip(NOT_ON_DEX.format(front_door))
    ctx["userinfo"] = argocd_dex.userinfo(ctx["session"], ctx["url"])


@then("it shows me signed in under my own name")
def signed_in_under_own_name(ctx: dict) -> None:
    info = ctx["userinfo"]
    assert info.get("loggedIn") is True, info
    assert ctx["email"] in (info.get("username"), info.get("email")), info


@then("it does not ask me for a separate password")
def no_separate_password(ctx: dict) -> None:
    # The session came from Dex's single sign-on, not Argo CD's own admin password.
    assert "/api/dex" in ctx["userinfo"].get("iss", ""), ctx["userinfo"]


@when(parsers.parse('I sync the "{app}" application in {env}'))
def sync(ctx: dict, app: str, env: str) -> None:
    ctx["allowed"] = argocd_dex.can_i(ctx["session"], ctx["url"], "sync", PROJECTS[env], f"{app}-{APP_SUFFIX[env]}")


@then("Argo CD accepts the sync")
def accepts(ctx: dict) -> None:
    assert ctx["allowed"] is True


@then("Argo CD refuses it because only an approver may sync production")
def refuses(ctx: dict) -> None:
    assert ctx["allowed"] is False


@then("I see no applications")
def sees_no_applications(ctx: dict) -> None:
    assert argocd_dex.applications(ctx["session"], ctx["url"]) == []


@when("I open the DORA metrics dashboard in Grafana")
def open_dora_dashboard(ctx: dict) -> None:
    session = _grafana(ctx)
    ctx["dashboard"] = grafana_dex.dashboard(session, ctx["grafana_url"], DORA_DASHBOARD)


@then("I can read it")
def can_read_it(ctx: dict) -> None:
    assert ctx["dashboard"]["dashboard"]["uid"] == DORA_DASHBOARD


@then("Grafana does not let me save changes to it")
def cannot_save_it(ctx: dict) -> None:
    # Grafana's own answer for this user (meta.canSave); nothing is saved.
    assert ctx["dashboard"]["meta"]["canSave"] is False, ctx["dashboard"]["meta"]


@then("Grafana gives me no role")
def grafana_gives_no_role(ctx: dict) -> None:
    with pytest.raises(grafana_dex.SignInError, match="no role"):
        _grafana(ctx)
