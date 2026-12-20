"""The chaos experiments hit the workload where it runs: staging (#3053, chaos criterion of epic #1805).

The `fawkes` copy of python-fawkes-path was removed once staging and prod were verified, so an experiment that still
selects `fawkes` matches no pods (`Selected=False`) and proves nothing.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
# The one-shot experiments. The Schedule wrapping pod-kill has its own test (test_chaos_pod_kill_schedule.py).
EXPERIMENTS = sorted(
    p
    for p in (ROOT / "platform/apps/chaos-mesh/experiments").glob("python-fawkes-path-*.yaml")
    if not p.name.endswith("-schedule.yaml")
)
RUNBOOK = ROOT / "docs/runbooks/chaos-testing.md"


def _selector(path: Path) -> dict:
    return yaml.safe_load(path.read_text())["spec"]["selector"]


def test_there_are_two_experiments() -> None:
    assert {p.name for p in EXPERIMENTS} == {
        "python-fawkes-path-network-delay.yaml",
        "python-fawkes-path-pod-kill.yaml",
    }


def test_each_experiment_selects_the_staging_namespace_only() -> None:
    for path in EXPERIMENTS:
        selector = _selector(path)
        assert selector["namespaces"] == ["staging"], path.name
        assert selector["labelSelectors"] == {"app": "python-fawkes-path"}, path.name


def test_the_runbook_does_not_point_at_the_fawkes_namespace() -> None:
    text = RUNBOOK.read_text()
    assert not re.search(r"-n fawkes\b|namespace `fawkes`|in `fawkes`", text)
