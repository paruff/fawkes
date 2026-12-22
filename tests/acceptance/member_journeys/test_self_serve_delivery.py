"""Steps for self_serve_delivery.feature (AC-BETA-01) against a dev cluster, using the journey service.

The journey service is a service the owner scaffolded once from the python-service template (2026-12-21), used only
by this test so nightly commits do not touch the golden paths or their DORA numbers. Each run pushes one marker
commit to it and waits for the golden path to build, sign and deploy that commit to staging.

Settings, beyond the sign-in ones in conftest.py:
    JOURNEY_SERVICE        the service's name (Argo CD app <name>-staging, GitOps repository <name>-gitops)
    JOURNEY_OWNER          the GitHub owner of both repositories (default uFawkes, where the golden paths moved)
    JOURNEY_GITHUB_TOKEN   a token that may push to the service repository and read its GitOps repository
    JOURNEY_TIMEOUT        seconds to wait for each stage (default 1500)

Promotion: the pipeline opens promote-prod/<short sha> in the GitOps repository for the member and never merges it
(#3461). The journey checks that PR exists and that only an approver can merge it. Merging it is a person's step, and
scaffolding a new service would make a repository every run, so those steps skip and the feature keeps @wip.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from pytest_bdd import given, scenarios, then, when

sys.path.insert(0, str(Path(__file__).parent))
import argocd_dex
import journey_delivery

SERVICE = os.environ.get("JOURNEY_SERVICE", "")
OWNER = os.environ.get("JOURNEY_OWNER", "uFawkes")
GITOPS = f"{OWNER}/{SERVICE}-gitops"
TIMEOUT = float(os.environ.get("JOURNEY_TIMEOUT", "1500"))
INTERVAL = 60.0
NOT_NIGHTLY = "{} is not run nightly: {}"

pytestmark = pytest.mark.skipif(not SERVICE, reason="JOURNEY_SERVICE is not set")

scenarios("self_serve_delivery.feature")

_run: dict = {}


def _commit() -> str:
    """The one commit this run pushes, shared by the scenarios that follow it."""
    if "sha" not in _run:
        token = os.environ.get("JOURNEY_GITHUB_TOKEN")
        if not token:
            pytest.skip("JOURNEY_GITHUB_TOKEN is not set")
        _run["sha"] = journey_delivery.push_marker(f"{OWNER}/{SERVICE}", token)
    return _run["sha"]


def _passes(plane: str) -> bool:
    return journey_delivery.run_plane(plane, SERVICE, _commit()).returncode == 0


@when('I create a service from the "python-service" template in Backstage')
@then("a service repository and its GitOps repository exist")
@then("the service appears in the Backstage catalog with me as its owner")
@then("a pull request asks to onboard it to staging and production")
def scaffold() -> None:
    pytest.skip(NOT_NIGHTLY.format("Scaffolding", "it would make a new repository every run"))


@given("my scaffolded service is onboarded")
def onboarded(ctx: dict) -> None:
    names = {a["metadata"]["name"] for a in argocd_dex.applications(ctx["session"], ctx["url"])}
    assert f"{SERVICE}-staging" in names, f"the signed-in developer cannot see {SERVICE}-staging"


@when("I push a change to its main branch")
def push() -> None:
    _commit()


@then("a Tekton PipelineRun for that commit succeeds")
@given("the PipelineRun for my commit succeeded")
def pipeline_succeeded() -> None:
    if not _run.get("pipeline"):
        assert journey_delivery.wait_for(lambda: _passes("pipeline"), TIMEOUT, INTERVAL), "no successful PipelineRun"
        _run["pipeline"] = True


@then("the image for that commit is signed and has an SBOM attached")
def signed() -> None:
    assert _passes("security"), "the image for the commit is not signed or has no SBOM"


@then("Argo CD syncs my service in staging to that commit")
def synced() -> None:
    assert journey_delivery.wait_for(lambda: _passes("gitops"), TIMEOUT, INTERVAL), "staging never ran the commit"


@then("my service answers on its health endpoint in staging")
def healthy() -> None:
    assert journey_delivery.health_in_staging(SERVICE)


@given("my service runs my commit in staging")
def runs_in_staging() -> None:
    if not _run.get("staging"):
        synced()
        _run["staging"] = True


@when("I open a pull request that promotes it to production")
def promotion_opened() -> None:
    """The pipeline opens it for the member once staging runs the commit; the journey waits for it."""
    token = os.environ.get("JOURNEY_GITHUB_TOKEN")
    found: dict = {}

    def opened() -> bool:
        found["pr"] = journey_delivery.promotion_pr(GITOPS, _commit(), token)
        return found["pr"] is not None

    assert journey_delivery.wait_for(opened, TIMEOUT, INTERVAL), f"no promote-prod/{_commit()[:7]} PR in {GITOPS}"
    _run["promotion"] = found["pr"]["number"]


@then("it cannot merge until an approver reviews it")
def needs_approver() -> None:
    token = os.environ.get("JOURNEY_GITHUB_TOKEN")
    number = _run["promotion"]
    # GitHub reports "unknown" for a moment after a PR opens, so give it a few tries before judging.
    journey_delivery.wait_for(lambda: journey_delivery.approver_required(GITOPS, number, token)[0], 120, 15)
    ok, missing = journey_delivery.approver_required(GITOPS, number, token)
    assert ok, f"{GITOPS} PR #{number} could merge without an approver: {missing}"


@then("after an approver merges it, production runs my commit")
def production_runs() -> None:
    pytest.skip(NOT_NIGHTLY.format("Merging to production", "an approver merges the PR by hand"))
