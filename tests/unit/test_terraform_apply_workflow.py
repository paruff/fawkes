"""CI-gated apply covers the AKS Argo CD root on the self-hosted runner (#2190).

The AKS API server only allows the owner's LAN address, so GitHub-hosted runners cannot reach
it and the Helm provider would plan to create a release that already exists. The AKS root is
planned and applied by dedicated jobs on the self-hosted runner `nas`. The repo is public, so
those jobs must never run on pull_request events (fork code would run on the LAN).
"""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/terraform-apply.yml"
# Since the audit split (2026-12-18) the plan job lives in a reusable workflow called by
# terraform-apply.yml (push/dispatch) and terraform-pr-plan.yml (pull_request, hosted only),
# so a fork PR's copy of any triggered file cannot reach the self-hosted LAN runner.
PLAN_WORKFLOW = ROOT / ".github/workflows/terraform-plan.yml"
AKS_JOBS = ("aks-plan", "aks-apply")


def _text() -> str:
    return WORKFLOW.read_text()


def _plan_text() -> str:
    return PLAN_WORKFLOW.read_text()


def _jobs() -> dict:
    return yaml.safe_load(_text())["jobs"]


def _plan_jobs() -> dict:
    return yaml.safe_load(_plan_text())["jobs"]


def _runs(job: str, jobs: dict | None = None) -> str:
    return "\n".join(s.get("run", "") for s in (jobs if jobs is not None else _jobs())[job]["steps"])


def test_root_selection_includes_the_aks_argocd_root() -> None:
    """Without it a change under infra/azure-argocd is never planned or applied."""
    block = _plan_text().split("Select changed root modules", 1)[1].split("Terraform fmt check", 1)[0]
    assert "infra/azure-argocd" in block


def test_aks_jobs_run_on_the_self_hosted_runner() -> None:
    for job in AKS_JOBS:
        labels = _jobs()[job]["runs-on"]
        assert "self-hosted" in labels and "fawkes-lan" in labels, job


def test_self_hosted_jobs_never_run_on_pull_requests() -> None:
    """The repo is public: a fork PR must not reach the LAN runner."""
    for job in AKS_JOBS:
        condition = _jobs()[job]["if"]
        assert "github.event_name == 'push'" in condition, job
        assert "refs/heads/main" in condition, job


def test_aks_apply_waits_for_the_approval_environment() -> None:
    assert _jobs()["aks-apply"]["environment"] == "terraform-apply"
    assert "aks-plan" in _jobs()["aks-apply"]["needs"]


def test_aks_jobs_build_an_aks_kubeconfig_with_the_same_path() -> None:
    """The saved plan records the variable, so plan and apply must agree on the path."""
    for job in AKS_JOBS:
        runs = _runs(job)
        assert "az aks get-credentials" in runs, job
        assert "kubelogin convert-kubeconfig -l azurecli" in runs, job
        assert 'KC="$HOME/.kube/fawkes-dev-aks.config"' in runs, job
        assert 'echo "TF_VAR_kubeconfig_path=$KC" >> "$GITHUB_ENV"' in runs, job


def test_hosted_jobs_do_not_plan_or_apply_the_aks_root() -> None:
    """Hosted runners cannot reach the API server; planning there gives a false 'to add'."""
    assert "az aks get-credentials" not in _runs("terraform-plan", _plan_jobs())
    assert "az aks get-credentials" not in _runs("terraform-apply")
    # The reusable workflow's outputs are what needs.terraform-plan.outputs.* reads downstream.
    call_outputs = yaml.safe_load(_plan_text())[True]["workflow_call"]["outputs"]
    assert "aks_root" in call_outputs and "changes" in call_outputs
    assert "aks_root" in _plan_jobs()["terraform-plan"]["outputs"]
    select = _plan_text().split("Select changed root modules", 1)[1].split("Terraform fmt check", 1)[0]
    assert "aks_root=true; continue" in select


def test_failed_aks_apply_raises_the_alert() -> None:
    alert = _jobs()["alert-on-apply-failure"]
    assert "aks-apply" in alert["needs"]
    assert "needs.aks-apply.result == 'failure'" in alert["if"]


def _step(job: str, name: str, jobs: dict | None = None) -> dict:
    return next(s for s in (jobs if jobs is not None else _jobs())[job]["steps"] if s.get("name") == name)


def test_infra_azure_plan_gets_its_required_alert_email_from_a_secret() -> None:
    """infra/azure requires backup_alert_email (#2459); without it the plan fails (#2353, found on #3042).

    A secret, not a variable: variables are plain text in a public repo's logs.
    """
    env = _step("terraform-plan", "Generate Terraform plans", _plan_jobs())["env"]
    assert env["TF_VAR_backup_alert_email"] == "${{ secrets.BACKUP_ALERT_EMAIL }}"


def test_the_apply_step_does_not_need_the_alert_email() -> None:
    """It applies the saved plan, which already carries the value; keep the secret out of the apply step."""
    env = _step("terraform-apply", "Apply Terraform plans").get("env") or {}
    assert "TF_VAR_backup_alert_email" not in env


def test_no_alert_address_is_written_into_the_workflow() -> None:
    assert "@" not in "".join(
        line
        for line in _text().splitlines() + _plan_text().splitlines()
        if "backup_alert_email" in line.lower() or "BACKUP_ALERT" in line
    ).replace("secrets.BACKUP_ALERT_EMAIL", "")


def test_self_hosted_jobs_install_terraform_without_the_node_wrapper() -> None:
    # setup-terraform's default wrapper is a Node script (`#!/usr/bin/env node`); the nas runner
    # image has no node, so the AKS plan died with "node: No such file or directory" (#3049).
    # Nothing in these jobs reads the wrapper's stdout/stderr/exitcode outputs.
    for job in AKS_JOBS:
        (setup,) = [s for s in _jobs()[job]["steps"] if s.get("uses", "").startswith("hashicorp/setup-terraform@")]
        assert setup["with"].get("terraform_wrapper") is False, job
        assert not any(".outputs.stdout" in str(s) or ".outputs.exitcode" in str(s) for s in _jobs()[job]["steps"]), job


def _on() -> dict:
    return yaml.safe_load(_text())[True]  # PyYAML reads the key `on` as True


def test_the_aks_plan_can_be_started_by_hand_on_main_only() -> None:
    # The AKS plan otherwise runs only on a push that changes infra/azure-argocd, and a re-run
    # reuses the old commit, so a no-op PR was needed to get a plan (#3049).
    assert "workflow_dispatch" in _on()
    select = _plan_text().split("Select changed root modules", 1)[1].split("Terraform fmt check", 1)[0]
    assert 'EVENT_NAME" == "workflow_dispatch"' in select and "aks_root=true" in select
    condition = _jobs()["aks-plan"]["if"]
    assert "github.event_name == 'workflow_dispatch'" in condition and "refs/heads/main" in condition
    assert "pull_request" not in condition
    assert "github.event_name == 'workflow_dispatch'" in _jobs()["aks-apply"]["if"]


def test_the_aks_plan_exposes_its_summary_line_as_an_output() -> None:
    outputs = _jobs()["aks-plan"]["outputs"]
    assert "plan_summary" in outputs and "to_add" in outputs
    assert "$GITHUB_OUTPUT" in _step("aks-plan", "Plan infra/azure-argocd")["run"]


def test_a_plan_that_creates_resources_fails_unless_allowed() -> None:
    # The live Argo CD release is imported, so "to add" means a wrong state or backend: never approve it.
    # An adopter's first install does create it and sets vars.AKS_ALLOW_ADD.
    step = _step("aks-plan", "Plan infra/azure-argocd")
    assert step["env"]["AKS_ALLOW_ADD"] == "${{ vars.AKS_ALLOW_ADD }}"
    run = step["run"]
    assert "to add" in run and 'AKS_ALLOW_ADD:-}" != true' in run
    assert run.index("GITHUB_OUTPUT") < run.index("::error::The plan creates")  # the summary is written first


def test_a_rejected_approval_does_not_raise_the_failed_apply_alert() -> None:
    # A rejected environment approval makes the job fail without running a step, which opened
    # issue #3104 for an apply nobody ran. Only a job that started can have failed.
    for job in ("terraform-apply", "aks-apply"):
        assert _jobs()[job]["outputs"]["started"] == "${{ steps.start.outputs.started }}", job
        start = next(s for s in _jobs()[job]["steps"] if s.get("id") == "start")
        assert 'started=true" >> "$GITHUB_OUTPUT"' in start["run"], job
        assert (
            f"needs.{job}.result == 'failure' && needs.{job}.outputs.started == 'true'"
            in _jobs()["alert-on-apply-failure"]["if"]
        ), job


# --- Dependabot pull requests cannot plan (#3093) ---------------------------------------------------------------------
# Dependabot-triggered runs get Dependabot's secret store, not the Actions secrets, so `azure/login` has no client-id
# and the plan fails before it reads any state. They are validated (fmt, init -backend=false, validate, tflint) instead.


def _select_roots_script() -> str:
    step = next(s for s in _plan_jobs()["terraform-plan"]["steps"] if s.get("id") == "select-roots")
    return step["run"]


def _select_roots(
    tmp_path: Path, actor: str, event: str = "pull_request", root: str = "infra/azure"
) -> tuple[str, str]:
    """Runs the real "Select changed root modules" script on a repo where `root` changed; returns (roots, aks_root)."""
    repo = tmp_path / "repo"
    (repo / root).mkdir(parents=True)
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run([*git[:3], "init", "-q"], check=True)
    (repo / root / "versions.tf").write_text("# v1\n")
    (repo / root / "backend.tf").write_text('terraform {\n  backend "azurerm" {}\n}\n')
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "base"], check=True)
    base = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    (repo / root / "versions.tf").write_text("# v2\n")
    subprocess.run([*git, "commit", "-q", "-am", "bump"], check=True)
    head = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    out, summary = tmp_path / "output", tmp_path / "summary"
    env = {
        **os.environ,
        "EVENT_NAME": event,
        "ACTOR": actor,
        "PR_BASE_SHA": base,
        "PUSH_BEFORE_SHA": base,
        "HEAD_SHA": head,
        "HAS_AWS": "false",
        "HAS_AZURE": "true",
        "GITHUB_OUTPUT": str(out),
        "GITHUB_STEP_SUMMARY": str(summary),
    }
    subprocess.run(
        ["bash", "-c", _select_roots_script()], cwd=repo, env=env, check=True, capture_output=True, text=True
    )
    values = dict(line.split("=", 1) for line in out.read_text().splitlines() if "=" in line)
    return values["roots"], values["aks_root"]


def test_a_dependabot_pull_request_plans_no_root(tmp_path: Path) -> None:
    roots, aks_root = _select_roots(tmp_path, actor="dependabot[bot]")
    assert roots == ""  # so the Azure login, the plan and the PR comment steps (all `roots != ''`) are skipped
    assert aks_root == "false"


def test_a_person_changing_infra_azure_still_gets_it_planned(tmp_path: Path) -> None:
    roots, _ = _select_roots(tmp_path, actor="paruff")
    assert roots == "infra/azure"


def test_dependabot_is_only_skipped_on_pull_requests(tmp_path: Path) -> None:
    """A merge to main plans and applies as usual, whoever the actor is."""
    roots, _ = _select_roots(tmp_path, actor="dependabot[bot]", event="push", root="infra/terraform/argocd")
    assert roots == "infra/terraform/argocd"


def test_infra_azure_is_never_planned_for_apply_on_main(tmp_path: Path) -> None:
    """It takes the admin role and allowed IP from whoever runs it: a CI apply hands the cluster to the runner (#3306)."""
    roots, _ = _select_roots(tmp_path, actor="paruff", event="push")
    assert roots == ""


def test_the_apply_loop_skips_an_infra_azure_plan_too() -> None:
    assert 'if [[ "$DIR" == infra/azure ]]; then\n              echo "::warning::Skipping infra/azure' in _text()


@pytest.mark.parametrize(
    "step", ["Terraform fmt check", "Terraform init and validate (per module, no backend)", "Run TFLint"]
)
def test_dependabot_pull_requests_still_run_the_checks_that_need_no_credentials(step: str) -> None:
    found = next(s for s in _plan_jobs()["terraform-plan"]["steps"] if s.get("name") == step)
    assert "if" not in found, f"{step} must run for every actor"


@pytest.mark.parametrize("workflow", [PLAN_WORKFLOW, WORKFLOW], ids=["plan", "apply"])
def test_ci_reads_infra_azure_state_from_the_key_in_its_backend_tf(workflow: Path) -> None:
    """fawkes-dev-aks was applied from backend.tf's key. Any other key is an empty state: PR #3306's plan was 18 to add."""
    backend = (ROOT / "infra/azure/backend.tf").read_text()
    key = next(
        line.split("=", 1)[1].strip().strip('"')
        for line in backend.splitlines()
        if line.strip().startswith("key ") and "=" in line
    )
    assert f'== infra/azure ]]; then state_key="{key}"; fi' in workflow.read_text()
