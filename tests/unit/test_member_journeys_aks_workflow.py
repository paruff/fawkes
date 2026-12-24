"""The sign_in member journey runs against AKS every night (owner's pick on #3418 question 4, 2026-12-24)."""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/member-journeys-aks.yml"


def load() -> dict:
    return yaml.safe_load(WORKFLOW.read_text())


def job() -> dict:
    (only,) = load()["jobs"].values()
    return only


def steps_text() -> str:
    return "\n".join(str(s) for s in job()["steps"])


def test_runs_nightly_and_on_demand_on_the_lan_runner() -> None:
    triggers = load().get("on") or load()[True]  # PyYAML reads the bare key `on` as True
    assert "schedule" in triggers and "workflow_dispatch" in triggers
    assert job()["runs-on"] == ["self-hosted", "fawkes-lan"]
    assert job()["timeout-minutes"] <= 20


def test_runs_sign_in_against_aks_argocd_and_grafana() -> None:
    text = steps_text()
    assert "acceptance/member_journeys/test_sign_in.py" in text
    urls = {k: v for step in job()["steps"] for k, v in (step.get("env") or {}).items() if k.endswith("_URL")}
    assert urls["FAWKES_ARGOCD_URL"] == "https://argocd.platform.ufawkes.dev"
    assert urls["FAWKES_GRAFANA_URL"] == "https://grafana.platform.ufawkes.dev"


def test_passwords_come_from_the_cluster_masked_and_never_from_the_repo() -> None:
    text = steps_text()
    assert "argocd-dex-test-users" in text
    assert "::add-mask::" in text
    for role in ("DEVELOPER", "APPROVER", "OUTSIDER"):
        assert f"FAWKES_DEX_{role}_PASSWORD" in text


def test_only_reads_and_pins_every_action_by_sha() -> None:
    assert load()["permissions"] == {"contents": "read"}
    for step in job()["steps"]:
        if "uses" in step:
            assert "@" in step["uses"] and len(step["uses"].split("@")[1].split()[0]) == 40, step["uses"]
