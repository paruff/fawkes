"""Steps for sign_in.feature (AC-BETA-04) against a dev cluster's Argo CD, signed in through Dex's test login.

Runs only when the cluster settings are in the environment; the nightly job reads the test users' passwords from
the cluster and never prints them:
    FAWKES_ARGOCD_URL, FAWKES_DEX_DEVELOPER_PASSWORD, FAWKES_DEX_APPROVER_PASSWORD, FAWKES_DEX_OUTSIDER_PASSWORD.

"Argo CD accepts the sync" is Argo CD's own RBAC answer (`argocd account can-i sync`), so a run changes nothing.
Backstage and Grafana do not sign in through Dex yet, so their steps skip and the feature keeps @wip.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

sys.path.insert(0, str(Path(__file__).parent))
import argocd_dex

USERS = {
    "developers": ("fawkes-test-developer@fawkes.test", "FAWKES_DEX_DEVELOPER_PASSWORD"),
    "approvers": ("fawkes-test-approver@fawkes.test", "FAWKES_DEX_APPROVER_PASSWORD"),
    "neither": ("fawkes-test-outsider@fawkes.test", "FAWKES_DEX_OUTSIDER_PASSWORD"),
}
PROJECTS = {"staging": "golden-paths-staging", "production": "golden-paths-prod"}
APP_SUFFIX = {"staging": "staging", "production": "prod"}
NOT_ON_DEX = "{} does not sign in through Dex on the dev clusters yet"

pytestmark = pytest.mark.skipif(not os.environ.get("FAWKES_ARGOCD_URL"), reason="no dev cluster configured")

scenarios("sign_in.feature")


@pytest.fixture
def ctx() -> dict:
    return {"url": os.environ.get("FAWKES_ARGOCD_URL", "").rstrip("/")}


def _sign_in(ctx: dict, team: str) -> None:
    email, var = USERS[team]
    password = os.environ.get(var)
    if not password:
        pytest.skip(f"{var} is not set")
    ctx["email"] = email
    ctx["session"] = argocd_dex.sign_in(ctx["url"], email, password)


@given(parsers.parse('I am signed in as a member of the "{team}" team'))
def signed_in_as(ctx: dict, team: str) -> None:
    _sign_in(ctx, team)


@given("I am signed in as someone in neither team")
def signed_in_as_outsider(ctx: dict) -> None:
    _sign_in(ctx, "neither")


@when(parsers.parse("I open {front_door}"))
def open_front_door(ctx: dict, front_door: str) -> None:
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
@then("I can read it")
@then("Grafana does not let me save changes to it")
@then("Grafana gives me no role")
def grafana() -> None:
    pytest.skip(NOT_ON_DEX.format("Grafana"))
