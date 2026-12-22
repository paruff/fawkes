"""CI builds a cluster from a tagged release, verifies it and destroys it, only inside fawkes-verify-rg (#2353, AC-BETA-03)."""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/verify-release-cluster.yml"
RESOURCE_GROUP = "fawkes-verify-rg"


def load() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())


def triggers() -> dict:
    wf = load()
    return wf.get("on") or wf[True]  # PyYAML reads the bare key `on` as True


def steps() -> list[dict]:
    (only,) = load()["jobs"].values()
    return only["steps"]


def text() -> str:
    return WORKFLOW.read_text()


def test_runs_only_on_demand_with_a_release_tag_input() -> None:
    on = triggers()
    assert set(on) == {"workflow_dispatch"}
    assert "release_tag" in on["workflow_dispatch"]["inputs"]


def test_builds_from_the_release_tag_not_main() -> None:
    assert "inputs.release_tag" in text()


def test_every_resource_group_is_the_verification_group() -> None:
    assert RESOURCE_GROUP in text()
    for line in text().splitlines():
        if "backend-config" in line or "TF_STATE_" in line or "module.resource_group" in line:
            continue  # the state store is the owner's, not the verification group
        if "resource-group" in line or "resource_group" in line or " -g " in line:
            assert RESOURCE_GROUP in line or "VERIFY_RG" in line, line


def test_destroy_runs_even_when_verification_fails() -> None:
    destroy = [s for s in steps() if "destroy" in str(s.get("name", "")).lower()]
    assert destroy, "no destroy step"
    assert all(str(s.get("if", "")).startswith("always()") for s in destroy)
    # Nothing to destroy when the login failed, so the destroy steps do not add their own errors.
    assert all("steps.login.outcome == 'success'" in s["if"] for s in destroy)


def test_job_is_bounded_and_logs_dora_timestamps() -> None:
    (only,) = load()["jobs"].values()
    assert "timeout-minutes" in only
    assert "job-start" in text() and "job-finish" in text()
    assert "github.sha" in text()


def test_only_runs_from_main_and_checks_the_tag_shape() -> None:
    (only,) = load()["jobs"].values()
    assert "refs/heads/main" in only["if"]
    assert "^v[0-9]+" in text()


def test_the_owners_resource_group_is_never_destroyed() -> None:
    body = text()
    assert body.index("state rm module.resource_group") < body.index("terraform destroy")
    assert "az group delete" not in body


def test_the_azurerm_pin_follows_the_tags_modules() -> None:
    """The copied example may lag the release it is copied from (v0.3.170); the run builds what the tag's modules need."""
    body = text()
    assert "modules/azure/network/main.tf" in body
    assert "hashicorp/azurerm" in body


def test_the_user_pool_size_is_an_input_defaulting_to_one_node() -> None:
    """spaincentral allows 10 vCPUs; 1 system + 3 user nodes of 4 vCPUs needs 16 (run 51052940985)."""
    inputs = triggers()["workflow_dispatch"]["inputs"]
    assert inputs["user_pool_nodes"]["default"] == "1"
    assert "inputs.user_pool_nodes" in text()
    assert "min_count" in text() and "max_count" in text()


def test_the_user_pool_size_must_be_a_small_number() -> None:
    assert "^[1-9]$" in text()


def test_azure_login_is_refreshed_before_the_destroy_steps() -> None:
    """Run 51058867665: the login assertion lasts 5 minutes and the access token an hour, so a destroy
    that starts 53 minutes in died on `AADSTS700024` after deleting the cluster."""
    names = [str(s.get("name", "")) for s in steps()]
    refresh = names.index("Refresh Azure credentials")
    assert refresh < names.index("Destroy Argo CD") < names.index("Destroy the cluster")
    step = steps()[refresh]
    assert step["uses"].startswith("azure/login@")
    assert "steps.login.outcome == 'success'" in step["if"]
