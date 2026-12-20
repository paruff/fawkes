"""The AKS smoke-test workflow runs after every apply and nightly, and says what is missing (#3113, AC-BETA-01 and 05)."""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/aks-smoke-tests.yml"
SMOKE_FILES = ("test_argocd.py", "test_platform_services.py", "test_platform_workloads.py")


def load() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())


def triggers() -> dict:
    wf = load()
    return wf.get("on") or wf[True]  # PyYAML reads the bare key `on` as True


def job() -> dict:
    (only,) = load()["jobs"].values()
    return only


def steps_text() -> str:
    return "\n".join(str(s) for s in job()["steps"])


def test_runs_after_every_apply_on_main() -> None:
    run = triggers()["workflow_run"]
    assert run["workflows"] == ["CI-Gated Terraform Apply"]
    assert run["types"] == ["completed"]
    assert run["branches"] == ["main"]


def test_a_failed_apply_does_not_trigger_the_smoke_tests() -> None:
    assert "workflow_run.conclusion == 'success'" in job()["if"]


def test_also_runs_nightly_and_on_demand() -> None:
    assert "schedule" in triggers()
    assert "workflow_dispatch" in triggers()


def test_job_is_bounded_and_logs_dora_timestamps() -> None:
    assert job()["timeout-minutes"] <= 20
    text = steps_text()
    assert "job-start:" in text
    assert "job-finish:" in text
    assert "github.sha" in text


def test_permissions_are_read_only() -> None:
    assert load()["permissions"] == {"contents": "read"}


def test_every_action_is_pinned_to_a_sha() -> None:
    uses = [s["uses"] for s in job()["steps"] if "uses" in s]
    assert uses
    assert all(len(u.split("@")[1]) == 40 for u in uses), uses


def test_kubeconfig_comes_from_the_secret_only() -> None:
    assert "secrets.GOLDEN_PATH_KUBECONFIG" in steps_text()


def test_permissions_are_checked_before_the_tests_run() -> None:
    names = [s.get("name", "") for s in job()["steps"]]
    preflight = next(i for i, n in enumerate(names) if "permission" in n.lower())
    tests = next(i for i, n in enumerate(names) if "smoke tests" in n.lower())
    assert preflight < tests


def test_the_platform_smoke_files_are_run() -> None:
    text = steps_text()
    assert all(f in text for f in SMOKE_FILES)


def test_python_comes_from_setup_python_not_the_runners_venv_module() -> None:
    # The self-hosted runner has no python3-venv, so `python3 -m venv` fails (run 49801713266).
    steps = job()["steps"]
    names = [s.get("name", "") for s in steps]
    setup = next(i for i, s in enumerate(steps) if s.get("uses", "").startswith("actions/setup-python@"))
    install = next(i for i, n in enumerate(names) if "pytest" in n.lower() and "install" in n.lower())
    assert setup < install
    assert "python-version" in steps[setup]["with"]
    assert "-m venv" not in steps_text()
