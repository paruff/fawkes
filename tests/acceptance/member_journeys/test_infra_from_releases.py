"""Steps for infra_from_releases.feature (AC-BETA-03), run by Verify Release Cluster on the cluster it built.

The workflow builds AKS and Fawkes from a tag into a resource group of its own, waits until every application is
Synced and Healthy, then runs this with FAWKES_RELEASE_TAG and the cluster's kubeconfig. Elsewhere it skips.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import pytest
from pytest_bdd import given, scenarios, then, when

sys.path.insert(0, str(Path(__file__).parent))
import release_cluster

scenarios("infra_from_releases.feature")


@pytest.fixture
def release() -> dict:
    return {}


@given("an empty Azure subscription")
def empty_subscription(release: dict) -> None:
    tag = os.environ.get("FAWKES_RELEASE_TAG", "")
    if not tag:
        pytest.skip("FAWKES_RELEASE_TAG is not set: Verify Release Cluster runs this on the cluster it builds")
    assert re.fullmatch(r"v\d+\.\d+\.\d+", tag), f"FAWKES_RELEASE_TAG is not a release tag: {tag}"
    release["tag"] = tag


@when("I follow the release runbook with the tagged Terraform modules, Helm charts and Argo CD root app")
def built_from_the_tag(release: dict) -> None:
    revisions = release_cluster.fawkes_revisions(release_cluster.kubectl_json("applicationsets"))
    assert revisions == {release["tag"]}, f"the ApplicationSets build from {sorted(revisions)}, not {release['tag']}"
    off = release_cluster.off_the_tag(release_cluster.kubectl_json("applications"), release["tag"])
    assert not off, f"applications from the Fawkes repository not on {release['tag']}: {', '.join(off)}"


@then("AKS and the Fawkes platform are running")
def platform_running() -> None:
    release_cluster.assert_running(release_cluster.kubectl_json("applications"))


@then("the self-serve delivery journey passes on it")
def self_serve_passes() -> None:
    pytest.skip(
        "the journey service's pushes reach the dev clusters' pipelines, not a cluster built for one run; "
        "this step needs that wiring first, so the feature keeps @wip"
    )
