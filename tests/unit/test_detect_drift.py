"""Detect Bootstrap Drift compares Git with the cluster using only reads (#3156).

`kubectl diff` sends a dry-run apply, which needs create and patch, so the read-only golden-path-verifier account could
never run it. The script now renders Git, fetches the live objects with `get`, and compares them with
scripts/detect-drift.jq.
"""

import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/detect-drift.sh"
FILTER = ROOT / "scripts/detect-drift.jq"

FAKE_KUBECTL = """#!/usr/bin/env bash
echo "$*" >> "$FAKE_LOG"
case "$1" in
  cluster-info) exit 0 ;;
  kustomize) echo "kind: Rendered"; exit 0 ;;
  create) cat "$FAKE_DESIRED"; exit 0 ;;
  get)
    case "$*" in *secret*) exit 1 ;; esac
    cat "$FAKE_LIVE"
    [ -n "${FAKE_GET_ERR:-}" ] && echo "$FAKE_GET_ERR" >&2
    exit "${FAKE_GET_RC:-0}"
    ;;
  *) echo "unexpected kubectl verb: $1" >&2; exit 99 ;;
esac
"""


def project(name: str, **spec: object) -> dict:
    return {
        "apiVersion": "argoproj.io/v1alpha1",
        "kind": "AppProject",
        "metadata": {"name": name, "namespace": "argocd", "labels": {"app": "fawkes"}},
        "spec": {"description": name, **spec},
    }


def live_copy(obj: dict) -> dict:
    """What the API server stores: the object plus fields only the server sets."""
    live = json.loads(json.dumps(obj))
    live["metadata"].update(uid="u-1", resourceVersion="42", creationTimestamp="2026-12-01T00:00:00Z", generation=3)
    live["metadata"]["managedFields"] = [{"manager": "argocd"}]
    live["metadata"]["annotations"] = {"kubectl.kubernetes.io/last-applied-configuration": "{}"}
    live["spec"]["syncWindows"] = []  # a field Git does not set
    live["status"] = {"observed": True}
    return live


def drift(desired: list[dict], live: list[dict]) -> list[str]:
    out = subprocess.run(
        [
            "jq",
            "-n",
            "-r",
            "--argjson",
            "desired",
            json.dumps(desired),
            "--argjson",
            "live",
            json.dumps(live),
            "-f",
            str(FILTER),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout.splitlines()


# --- the comparison -------------------------------------------------------------------------------------------------


def test_no_drift_when_live_matches_and_only_the_server_added_fields() -> None:
    want = project("golden-paths")
    assert drift([want], [live_copy(want)]) == []


def test_an_object_missing_live_is_reported() -> None:
    assert drift([project("golden-paths-prod")], []) == ["MISSING AppProject/argocd/golden-paths-prod"]


def test_a_field_that_differs_is_reported_with_its_path_and_both_values() -> None:
    want = project("golden-paths", description="Git")
    live = live_copy(want)
    live["spec"]["description"] = "edited by hand"
    assert drift([want], [live]) == [
        'DIFFERS AppProject/argocd/golden-paths .spec.description: want "Git" have "edited by hand"'
    ]


def test_a_list_item_that_differs_is_reported() -> None:
    want = project("golden-paths", destinations=[{"namespace": "a"}, {"namespace": "b"}])
    live = live_copy(want)
    live["spec"]["destinations"][1]["namespace"] = "c"
    assert drift([want], [live]) == [
        'DIFFERS AppProject/argocd/golden-paths .spec.destinations[1].namespace: want "b" have "c"'
    ]


def test_a_list_with_an_item_removed_live_is_reported() -> None:
    want = project("golden-paths", destinations=[{"namespace": "a"}, {"namespace": "b"}])
    live = live_copy(want)
    live["spec"]["destinations"] = [{"namespace": "a"}]
    assert drift([want], [live]) == ["DIFFERS AppProject/argocd/golden-paths .spec.destinations: want 2 items have 1"]


def test_a_field_that_git_sets_but_live_lacks_is_reported() -> None:
    want = project("golden-paths", clusterResourceWhitelist=[{"group": "*", "kind": "*"}])
    live = live_copy(project("golden-paths"))
    assert len(drift([want], [live])) == 1
    assert drift([want], [live])[0].startswith("DIFFERS AppProject/argocd/golden-paths .spec.clusterResourceWhitelist")


def test_every_missing_and_differing_object_is_reported() -> None:
    a, b, c = project("a"), project("b", description="Git"), project("c")
    live_b = live_copy(b)
    live_b["spec"]["description"] = "other"
    found = drift([a, b, c], [live_copy(a), live_b])
    assert sorted(line.split(" ")[0] for line in found) == ["DIFFERS", "MISSING"]


# --- the script -----------------------------------------------------------------------------------------------------


@pytest.fixture
def run(tmp_path: Path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    kubectl = bin_dir / "kubectl"
    kubectl.write_text(FAKE_KUBECTL)
    kubectl.chmod(0o755)
    log = tmp_path / "calls.log"
    log.touch()

    def _run(desired: list[dict], live: list[dict], get_rc: int = 0, get_err: str = "") -> subprocess.CompletedProcess:
        (tmp_path / "desired.json").write_text("\n".join(json.dumps(o) for o in desired))
        (tmp_path / "live.json").write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": live}))
        env = {
            **os.environ,
            "PATH": f"{bin_dir}:{os.environ['PATH']}",
            "FAKE_LOG": str(log),
            "FAKE_DESIRED": str(tmp_path / "desired.json"),
            "FAKE_LIVE": str(tmp_path / "live.json"),
            "FAKE_GET_RC": str(get_rc),
            "FAKE_GET_ERR": get_err,
            "SLACK_WEBHOOK_URL": "",
            "MATTERMOST_WEBHOOK_URL": "",
        }
        result = subprocess.run([str(SCRIPT)], check=False, capture_output=True, text=True, env=env, timeout=60)
        result.calls = log.read_text().splitlines()  # type: ignore[attr-defined]
        return result

    return _run


def test_script_exits_0_when_live_matches_git(run) -> None:
    want = project("golden-paths")
    result = run([want], [live_copy(want)])
    assert result.returncode == 0, result.stdout + result.stderr


def test_script_exits_1_and_names_the_missing_object(run) -> None:
    want = project("golden-paths-prod")
    result = run(
        [want],
        [],
        get_rc=1,
        get_err='Error from server (NotFound): appprojects.argoproj.io "golden-paths-prod" not found',
    )
    assert result.returncode == 1, result.stdout + result.stderr
    assert "MISSING AppProject/argocd/golden-paths-prod" in result.stdout


def test_script_exits_1_and_names_the_changed_field(run) -> None:
    want = project("golden-paths", description="Git")
    live = live_copy(want)
    live["spec"]["description"] = "other"
    result = run([want], [live])
    assert result.returncode == 1, result.stdout + result.stderr
    assert ".spec.description" in result.stdout


def test_script_exits_2_when_the_cluster_refuses_a_read(run) -> None:
    want = project("golden-paths")
    forbidden = 'Error from server (Forbidden): appprojects.argoproj.io is forbidden: User "x" cannot get resource'
    result = run([want], [], get_rc=1, get_err=forbidden)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "forbidden" in (result.stdout + result.stderr).lower()  # the cause is reported, not swallowed


def test_script_never_asks_the_api_server_to_write(run) -> None:
    want = project("golden-paths")
    result = run([want], [live_copy(want)])
    verbs = {call.split()[0] for call in result.calls}
    assert verbs <= {"cluster-info", "kustomize", "create", "get"}, result.calls
    assert all("--dry-run=client" in call for call in result.calls if call.startswith("create")), result.calls
