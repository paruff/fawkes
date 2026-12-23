"""A DaemonSet is expected only on the nodes whose taints it tolerates (#3447).

k3s-lan's intermittent machines carry `fawkes.io/intermittent=true:NoSchedule` on purpose, so a collector that
doesn't tolerate it is right not to run there.
"""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("scheduling", ROOT / "tests/smoke/scheduling.py")
assert _SPEC and _SPEC.loader
scheduling = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(scheduling)

INTERMITTENT = {"key": "fawkes.io/intermittent", "value": "true", "effect": "NoSchedule"}
CONTROL_PLANE = {"key": "node-role.kubernetes.io/control-plane", "effect": "NoSchedule"}
CP_TOLERATION = {"key": "node-role.kubernetes.io/control-plane", "operator": "Exists", "effect": "NoSchedule"}


def node(name: str, *taints: dict) -> dict:
    return {"metadata": {"name": name}, "spec": {"taints": list(taints)} if taints else {}}


def test_an_untainted_node_is_schedulable() -> None:
    assert scheduling.schedulable([node("a")], []) == ["a"]


def test_an_untolerated_noschedule_taint_excludes_the_node() -> None:
    nodes = [node("a"), node("paruff-ser", INTERMITTENT)]
    assert scheduling.schedulable(nodes, [CP_TOLERATION]) == ["a"]


def test_a_tolerated_taint_keeps_the_node() -> None:
    assert scheduling.schedulable([node("cp", CONTROL_PLANE)], [CP_TOLERATION]) == ["cp"]


def test_exists_without_a_key_tolerates_everything() -> None:
    assert scheduling.schedulable([node("x", INTERMITTENT, CONTROL_PLANE)], [{"operator": "Exists"}]) == ["x"]


def test_equal_needs_the_same_value() -> None:
    wrong = {"key": "fawkes.io/intermittent", "operator": "Equal", "value": "false", "effect": "NoSchedule"}
    right = {"key": "fawkes.io/intermittent", "operator": "Equal", "value": "true"}
    assert scheduling.schedulable([node("x", INTERMITTENT)], [wrong]) == []
    assert scheduling.schedulable([node("x", INTERMITTENT)], [right]) == ["x"]


def test_a_prefer_noschedule_taint_does_not_exclude() -> None:
    soft = {"key": "k", "value": "v", "effect": "PreferNoSchedule"}
    assert scheduling.schedulable([node("x", soft)], []) == ["x"]


def test_a_daemonset_still_counts_a_not_ready_node_but_not_an_intermittent_one() -> None:
    not_ready = {"key": "node.kubernetes.io/not-ready", "effect": "NoExecute"}
    ds = {"spec": {"template": {"spec": {"tolerations": [CP_TOLERATION]}}}}
    nodes = [node("a", not_ready), node("paruff-ser", INTERMITTENT, not_ready), node("cp", CONTROL_PLANE)]
    assert scheduling.daemonset_nodes(nodes, ds) == ["a", "cp"]
