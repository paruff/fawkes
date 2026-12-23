"""Chaos Mesh is an add-on: its manifests stay, but no default app list installs it (#3117, AC-BETA-06)."""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
BOOTSTRAP = ROOT / "platform/bootstrap"
APPS = ROOT / "platform/apps/chaos-mesh"
RUNBOOK = ROOT / "docs/runbooks/chaos-testing.md"
APPLICATIONS = ["chaos-mesh-application.yaml", "chaos-mesh-experiments-application.yaml"]


@pytest.mark.parametrize("name", ["platform-applicationset.yaml", "path-based-applications.yaml"])
def test_no_default_app_list_installs_chaos_mesh(name: str) -> None:
    generators = yaml.safe_load((BOOTSTRAP / name).read_text())["spec"]["generators"]
    paths = [f["path"] for g in generators for m in g["matrix"]["generators"] if "git" in m for f in m["git"]["files"]]
    assert len(paths) > 5, "the list was not read"
    assert [p for p in paths if "chaos" in p] == []


@pytest.mark.parametrize("name", APPLICATIONS)
def test_each_application_can_still_be_installed_by_hand(name: str) -> None:
    app = yaml.safe_load((APPS / name).read_text())
    assert (app["kind"], app["metadata"]["namespace"]) == ("Application", "argocd")
    assert f"kubectl apply -f platform/apps/chaos-mesh/{name}" in RUNBOOK.read_text()


def test_the_runbook_removes_the_experiments_before_the_controller() -> None:
    """The controller clears the finalizers on its experiments; without it their deletion hangs."""
    text = RUNBOOK.read_text()
    experiments = text.index("kubectl delete application chaos-mesh-experiments -n argocd")
    controller = text.index("kubectl delete application chaos-mesh -n argocd")
    assert experiments < controller
