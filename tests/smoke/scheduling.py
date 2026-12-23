"""Which nodes a DaemonSet may run on, from the nodes' taints and its pods' tolerations (#3447).

Only NoSchedule and NoExecute taints keep a pod off a node; PreferNoSchedule doesn't. Matching follows Kubernetes: an
`Exists` toleration with no key tolerates every taint, otherwise the keys must match, `Equal` (the default) also needs
the same value, and a toleration without an effect matches every effect.
"""

HARD_EFFECTS = {"NoSchedule", "NoExecute"}


def tolerates(toleration: dict, taint: dict) -> bool:
    operator = toleration.get("operator", "Equal")
    if not toleration.get("key"):
        return operator == "Exists" and toleration.get("effect", "") in ("", taint.get("effect"))
    if toleration["key"] != taint.get("key"):
        return False
    if operator != "Exists" and toleration.get("value", "") != taint.get("value", ""):
        return False
    return toleration.get("effect", "") in ("", taint.get("effect"))


def schedulable(nodes: list[dict], tolerations: list[dict]) -> list[str]:
    """Names of the nodes whose every hard taint is tolerated."""
    return [
        n["metadata"]["name"]
        for n in nodes
        if all(
            any(tolerates(t, taint) for t in tolerations)
            for taint in n.get("spec", {}).get("taints", [])
            if taint.get("effect") in HARD_EFFECTS
        )
    ]


# The DaemonSet controller adds these to every DaemonSet pod, so a NotReady, pressured or cordoned node still counts.
DAEMONSET_AUTO_TOLERATIONS = [
    {"key": f"node.kubernetes.io/{key}", "operator": "Exists", "effect": effect}
    for key, effect in [
        ("not-ready", "NoExecute"),
        ("unreachable", "NoExecute"),
        ("disk-pressure", "NoSchedule"),
        ("memory-pressure", "NoSchedule"),
        ("pid-pressure", "NoSchedule"),
        ("unschedulable", "NoSchedule"),
        ("network-unavailable", "NoSchedule"),
    ]
]


def daemonset_nodes(nodes: list[dict], daemonset: dict) -> list[str]:
    """Names of the nodes a DaemonSet should run a pod on, by taints and tolerations alone."""
    own = daemonset["spec"]["template"]["spec"].get("tolerations", [])
    return schedulable(nodes, own + DAEMONSET_AUTO_TOLERATIONS)
