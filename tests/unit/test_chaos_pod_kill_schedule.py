"""A Chaos Mesh Schedule kills one staging pod on a cron, with nobody applying it each time (#1805 chaos criterion).

The criterion: "A chaos experiment runs against staging without a human manually triggering each step". The one-shot
PodChaos in python-fawkes-path-pod-kill.yaml needs a person to apply it; this Schedule re-creates it on a cron.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCHEDULES = ROOT / "platform/apps/chaos-mesh/schedules"
SCHEDULE = SCHEDULES / "python-fawkes-path-pod-kill-schedule.yaml"
APPLICATION = ROOT / "platform/apps/chaos-mesh/chaos-mesh-experiments-application.yaml"
PATH_BASED = ROOT / "platform/bootstrap/path-based-applications.yaml"


def _doc() -> dict:
    return yaml.safe_load(SCHEDULE.read_text())


def test_it_is_a_chaos_mesh_schedule_in_the_chaos_mesh_namespace() -> None:
    doc = _doc()
    assert (doc["apiVersion"], doc["kind"]) == ("chaos-mesh.org/v1alpha1", "Schedule")
    assert doc["metadata"]["namespace"] == "chaos-mesh"


def test_it_runs_on_a_five_field_cron() -> None:
    assert len(_doc()["spec"]["schedule"].split()) == 5


def test_it_kills_one_staging_pod_of_the_golden_path_service() -> None:
    spec = _doc()["spec"]
    assert spec["type"] == "PodChaos"
    pod_chaos = spec["podChaos"]
    assert (pod_chaos["action"], pod_chaos["mode"]) == ("pod-kill", "one")
    assert pod_chaos["selector"]["namespaces"] == ["staging"]
    assert pod_chaos["selector"]["labelSelectors"] == {"app": "python-fawkes-path"}


def test_runs_never_overlap_and_history_is_bounded() -> None:
    spec = _doc()["spec"]
    assert spec["concurrencyPolicy"] == "Forbid"
    assert 0 < spec["historyLimit"] <= 10
    assert 0 < spec["startingDeadlineSeconds"] <= 600


def test_it_carries_the_platform_labels() -> None:
    assert {"app", "component", "managed-by"} <= set(_doc()["metadata"]["labels"])


def test_an_argocd_application_syncs_only_the_schedules_directory() -> None:
    """Wired into Argo CD (owner-approved 2026-12-16): the Schedule runs without anyone applying it."""
    app = yaml.safe_load(APPLICATION.read_text())
    assert app["kind"] == "Application"
    assert app["spec"]["source"]["path"] == "platform/apps/chaos-mesh/schedules"
    assert app["spec"]["destination"]["namespace"] == "chaos-mesh"
    assert app["spec"]["syncPolicy"]["automated"] == {"prune": True, "selfHeal": True}
    # chaos-mesh creates the namespace and the CRDs; this Application must not.
    assert "CreateNamespace=false" in app["spec"]["syncPolicy"]["syncOptions"]
    assert int(app["metadata"]["annotations"]["argocd.argoproj.io/sync-wave"]) > 0


def test_the_schedules_directory_holds_only_the_schedule() -> None:
    assert [p.name for p in SCHEDULES.iterdir()] == ["python-fawkes-path-pod-kill-schedule.yaml"]


def test_the_application_is_listed_in_the_path_based_applicationset() -> None:
    text = PATH_BASED.read_text()
    assert 'path: "platform/apps/chaos-mesh/chaos-mesh-experiments-application.yaml"' in text
