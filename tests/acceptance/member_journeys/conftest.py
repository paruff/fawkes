"""Shared steps for the member journeys: who is signed in, through Dex's test login on a dev cluster's Argo CD."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from pytest_bdd import given, parsers

sys.path.insert(0, str(Path(__file__).parent))
import argocd_dex

USERS = {
    "developers": ("fawkes-test-developer@fawkes.test", "FAWKES_DEX_DEVELOPER_PASSWORD"),
    "approvers": ("fawkes-test-approver@fawkes.test", "FAWKES_DEX_APPROVER_PASSWORD"),
    "neither": ("fawkes-test-outsider@fawkes.test", "FAWKES_DEX_OUTSIDER_PASSWORD"),
}


@pytest.fixture
def ctx() -> dict:
    return {"url": os.environ.get("FAWKES_ARGOCD_URL", "").rstrip("/")}


def _sign_in(ctx: dict, team: str) -> None:
    if not ctx["url"]:
        pytest.skip("FAWKES_ARGOCD_URL is not set")
    email, var = USERS[team]
    password = os.environ.get(var)
    if not password:
        pytest.skip(f"{var} is not set")
    ctx["email"] = email
    ctx["password"] = password  # Grafana's steps sign in through Dex too (#3418); never printed
    ctx["session"] = argocd_dex.sign_in(ctx["url"], email, password)


@given(parsers.parse('I am signed in as a member of the "{team}" team'))
def signed_in_as(ctx: dict, team: str) -> None:
    _sign_in(ctx, team)


@given("I am signed in as someone in neither team")
def signed_in_as_outsider(ctx: dict) -> None:
    _sign_in(ctx, "neither")
