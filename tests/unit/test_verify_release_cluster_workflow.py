"""CI builds a cluster from a tagged release, verifies it and destroys it, only inside fawkes-verify-rg (#2353, AC-BETA-03)."""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/verify-release-cluster.yml"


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
    assert "VERIFY_RG" in text()
    assert "^fawkes-verify" in text(), "the name must be confined to fawkes-verify*"
    for line in text().splitlines():
        if "backend-config" in line or "TF_STATE_" in line or "module.resource_group" in line:
            continue  # the state store is the owner's, not the verification group
        if "resource-group" in line or "resource_group" in line or " -g " in line:
            assert "VERIFY_RG" in line, line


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


def test_name_and_region_are_inputs_with_the_current_values_as_defaults() -> None:
    """spaincentral's vCPU quota is 10 and Azure will not raise it through the API; westeurope has room (#2353)."""
    inputs = triggers()["workflow_dispatch"]["inputs"]
    assert inputs["name"]["default"] == "fawkes-verify"
    assert inputs["location"]["default"] == "spaincentral"
    assert "VERIFY_LOCATION" not in load()["env"], "the region comes from the input now"


def test_each_name_has_its_own_state_and_the_default_keeps_the_old_keys() -> None:
    body = text()
    assert "STATE_AKS_KEY" in body and "STATE_ARGOCD_KEY" in body
    assert "key=verify-release-aks.tfstate" not in body
    # The default name gets an empty suffix, so it keeps verify-release-aks.tfstate and the state earlier runs left.
    assert 'if [ "$NAME_INPUT" != "fawkes-verify" ]' in body
    assert "verify-release-aks${suffix}.tfstate" in body


def step(name_part: str) -> dict:
    (found,) = [s for s in steps() if name_part in str(s.get("name", ""))]
    return found


def test_destroy_only_is_a_mode_defaulting_to_verify() -> None:
    mode = triggers()["workflow_dispatch"]["inputs"]["mode"]
    assert mode["type"] == "choice"
    assert mode["options"] == ["verify", "destroy-only"]
    assert mode["default"] == "verify"


def test_destroy_only_skips_everything_that_builds_or_verifies() -> None:
    for part in ("Build the cluster", "Install Argo CD", "Point Argo CD", "Verify every application"):
        assert "inputs.mode != 'destroy-only'" in str(step(part).get("if", "")), part


def test_destroy_only_still_destroys() -> None:
    for part in ("Destroy Argo CD", "Destroy the cluster"):
        assert "inputs.mode" not in str(step(part)["if"]), f"{part} must run in both modes"


def test_a_stale_state_lease_is_cleared_only_in_destroy_only_mode_before_the_destroy() -> None:
    names = [str(s.get("name", "")) for s in steps()]
    clear = step("Clear a stale state lease")
    assert clear["if"].startswith("inputs.mode == 'destroy-only'"), "a normal run must never break a lease"
    assert names.index(clear["name"]) < names.index("Destroy Argo CD")
    run = clear["run"]
    assert "lease break" in run and "STATE_AKS_KEY" in run and "STATE_ARGOCD_KEY" in run
    assert "fawkes-verify" not in run.replace("VERIFY", ""), "keys come from the checked inputs"


def test_the_destroy_steps_use_oidc_without_the_az_cli() -> None:
    # Without a client, tenant and subscription id the providers fall back to the az CLI,
    # whose 5-minute login assertion expires during a long destroy (run 51082349382, AADSTS700024).
    for part in ("Destroy Argo CD", "Destroy the cluster"):
        env = step(part)["env"]
        for key in ("ARM_CLIENT_ID", "ARM_TENANT_ID", "ARM_SUBSCRIPTION_ID"):
            assert key in env, f"{part} lacks {key}"
            assert "secrets." in env[key]


def test_the_cluster_destroy_does_not_drain_node_pools_one_by_one() -> None:
    # Deleting a pool drains it and honours PodDisruptionBudgets: run 51108982722 stuck 30 minutes on
    # kyverno's and failed. The pools go with the cluster, so they leave state before the destroy.
    run = step("Destroy the cluster")["run"]
    assert "module.aks.module.nodepools" in run
    assert run.index("module.aks.module.nodepools") < run.index("terraform destroy")
    assert "state rm" in run[: run.index("terraform destroy")]


def test_a_failed_health_check_prints_why_each_app_is_unhealthy_before_the_destroy() -> None:
    names = [str(s.get("name", "")) for s in steps()]
    diag = step("Explain the unhealthy applications")
    assert names.index("Verify every application is Synced and Healthy") < names.index(diag["name"])
    assert names.index(diag["name"]) < names.index("Refresh Azure credentials"), "the cluster is destroyed after"
    # Only after the check itself fails; never in destroy-only mode, which has no cluster to read.
    assert diag["if"].startswith("failure()") and "steps.verify.outcome == 'failure'" in diag["if"]
    assert step("Verify every application")["id"] == "verify"
    assert diag["timeout-minutes"] <= 10, "diagnostics must not eat the destroy's time"


def test_the_diagnostics_cover_apps_pods_events_and_storage() -> None:
    run = step("Explain the unhealthy applications")["run"]
    for needle in (
        "get applications",
        "operationState",
        "get events",
        "describe pod",
        "logs",
        "get pvc",
        "externalsecret",
    ):
        assert needle in run, f"missing {needle}"
    assert "${{" not in run, "values reach run: through env:, not interpolation"
    assert "KUBECONFIG" in text()


# The owner's answer to #3418 question 1 (option 1): the infra_from_releases journey runs on the cluster this
# workflow built, after the Synced and Healthy check and before the destroy. Its tests come from the workflow's own
# commit, because an older release tag predates them.
def test_the_release_journey_runs_on_the_built_cluster_before_the_destroy() -> None:
    names = [str(s.get("name", "")) for s in steps()]
    journey = step("Run the infra_from_releases journey")
    assert names.index("Verify every application is Synced and Healthy") < names.index(journey["name"])
    assert names.index(journey["name"]) < names.index("Refresh Azure credentials")
    assert "inputs.mode != 'destroy-only'" in journey["if"]
    assert journey["env"]["FAWKES_RELEASE_TAG"] == "${{ inputs.release_tag }}"
    assert "member_journeys/test_infra_from_releases.py" in journey["run"]
    assert "${{" not in journey["run"], "values reach run: through env:, not interpolation"
    assert journey["timeout-minutes"] <= 15, "the journey must not eat the destroy's time"


def test_the_journey_tests_come_from_the_workflows_commit_with_pinned_tools() -> None:
    checkout = step("Check out the member journeys")
    assert checkout["uses"].startswith("actions/checkout@")
    assert checkout["with"]["ref"] == "${{ github.sha }}"
    assert checkout["with"]["path"] == "journeys"
    assert checkout["with"]["persist-credentials"] is False
    assert "inputs.mode != 'destroy-only'" in checkout["if"]
    installs = [w for w in step("Run the infra_from_releases journey")["run"].split() if "==" in w]
    assert {w.split("==")[0] for w in installs} >= {"pytest", "pytest-bdd"}
