"""The recovery checks run nightly on the LAN runner and report to the status page (#3486, owner's pick 26 Dec 2026)."""

import importlib.util
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github/workflows"
WORKFLOW = WORKFLOWS / "recovery-checks.yml"


def load() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())


def steps(job: str) -> list[dict]:
    return load()["jobs"][job]["steps"]


def text(job: str) -> str:
    return "\n".join(str(s) for s in steps(job))


def step(job: str, name: str) -> dict:
    return next(s for s in steps(job) if s.get("name") == name)


def test_runs_nightly_and_on_demand_only_on_the_lan_runner() -> None:
    triggers = load().get("on") or load()[True]  # PyYAML reads the bare key `on` as True
    assert set(triggers) == {"schedule", "workflow_dispatch"}  # ADR-041: never pull_request on a self-hosted runner
    assert triggers["schedule"] == [{"cron": "45 23 * * *"}]
    assert load()["concurrency"]["cancel-in-progress"] is False
    for job in load()["jobs"].values():
        assert job["runs-on"] == ["self-hosted", "fawkes-lan"]
        assert job["timeout-minutes"] <= 60  # ends long before the 01:30 UTC OpenBao backup CronJob


def test_restore_checks_run_on_k3s_lan_only() -> None:
    body = text("restore")
    assert "secrets.LAN_K3S_KUBECONFIG" in body and "GOLDEN_PATH_KUBECONFIG" not in body
    assert '[ "$(kubectl config current-context)" = k3s-lan ]' in body
    run = step("restore", "Run the restore checks")["run"]
    assert "scripts/check-postgres-restore.py" in run and "--junit" in run
    assert "scripts/check-openbao-restore.py --context k3s-lan" in run


def test_alert_check_runs_on_aks_through_a_port_forward() -> None:
    body = text("alerts")
    assert "secrets.GOLDEN_PATH_KUBECONFIG" in body and "LAN_K3S_KUBECONFIG" not in body
    run = step("alerts", "Run the alert check")["run"]
    assert "port-forward -n monitoring svc/prometheus-alertmanager 9093" in run
    assert "scripts/check-alert-delivery.py --url http://localhost:9093" in run and "--junit" in run


def test_each_job_checks_its_access_first_and_fails_red() -> None:
    for job, check in (("restore", "Run the restore checks"), ("alerts", "Run the alert check")):
        names = [s.get("name") for s in steps(job)]
        assert names.index("Check permissions") < names.index(check)
        assert "auth can-i" in step(job, "Check permissions")["run"]
        assert "exit 1" in step(job, "Configure kubeconfig")["run"]
        assert step(job, check)["run"].rstrip().endswith('exit "$rc"')
        assert not any(s.get("continue-on-error") for s in steps(job))


def test_each_job_writes_and_uploads_its_status_report_even_when_red() -> None:
    for job, env in (("restore", "k3s-lan"), ("alerts", "staging")):
        write = step(job, "Write the status report")
        assert write["if"] == "always()"
        assert f"scripts/write-suite-report.py --suite recovery-checks --environment {env}" in write["run"]
        upload = step(job, "Upload the status report")
        assert upload["if"] == "always()" and upload["with"]["path"] == "reports/suite-*.json"
        assert upload["with"]["name"].startswith("suite-report-recovery-checks-")


def test_the_status_page_and_nightly_issues_follow_it() -> None:
    publisher = yaml.safe_load((WORKFLOWS / "publish-platform-status.yml").read_text())
    assert load()["name"] in publisher[True]["workflow_run"]["workflows"]
    spec = importlib.util.spec_from_file_location("nightly_issues", ROOT / "scripts/nightly-issues.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert ("recovery-checks", "recovery-checks.yml", True) in [tuple(s) for s in module.SUITES]


def test_only_reads_the_repo_and_pins_every_action_by_sha() -> None:
    assert load()["permissions"] == {"contents": "read"}
    for job in load()["jobs"].values():
        for s in job["steps"]:
            if "uses" in s:
                assert "@" in s["uses"] and len(s["uses"].split("@")[1].split()[0]) == 40, s["uses"]
