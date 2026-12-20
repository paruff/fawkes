"""The namespace generate policies leave platform namespaces alone (#2520).

Their NetworkPolicy allows egress only to DNS and the same namespace, so a platform namespace that
Argo CD creates after Kyverno would lose the API server, GitHub, ACME and other namespaces.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
POLICIES = ROOT / "platform/policies/generation-policies.yaml"
# Created outside platform/apps/: the cluster itself, and Argo CD by the bootstrap.
OUTSIDE_APPS = {"kube-system", "kube-public", "kube-node-lease", "default", "argocd"}
# Platform namespaces a rule covers on purpose: the default-deny NetworkPolicy applies to `fawkes` (#3263).
COVERED = {"generate-namespace-network-policy/generate-default-network-policy": {"fawkes"}}


def namespace_rules() -> dict[str, list[str]]:
    """Each generate rule that matches Namespaces, with the namespace names it excludes."""
    rules = {}
    for policy in yaml.safe_load_all(POLICIES.read_text()):
        if not policy:
            continue
        for rule in policy["spec"]["rules"]:
            if "generate" not in rule:
                continue
            kinds = [k for m in rule["match"]["any"] for k in m["resources"]["kinds"]]
            if "Namespace" in kinds:
                excluded = [n for e in rule.get("exclude", {}).get("any", []) for n in e["resources"].get("names", [])]
                rules[f"{policy['metadata']['name']}/{rule['name']}"] = excluded
    return rules


def platform_namespaces() -> set[str]:
    """Namespaces platform/apps/ creates: Namespace objects, and Applications with CreateNamespace=true."""
    found = set()
    for path in (ROOT / "platform/apps").rglob("*.y*ml"):
        for doc in yaml.safe_load_all(path.read_text()):
            if not isinstance(doc, dict):
                continue
            if doc.get("kind") == "Namespace":
                found.add(doc["metadata"]["name"])
            elif doc.get("kind") == "Application":
                spec = doc.get("spec") or {}
                if "CreateNamespace=true" in ((spec.get("syncPolicy") or {}).get("syncOptions") or []):
                    found.add(spec["destination"]["namespace"])
    return found


def test_all_four_namespace_generate_rules_are_checked() -> None:
    assert len(namespace_rules()) == 4


def test_the_four_rules_share_one_exclude_list() -> None:
    lists = {tuple(sorted(set(names) | COVERED.get(rule, set()))) for rule, names in namespace_rules().items()}
    assert len(lists) == 1


def test_no_generate_rule_matches_a_namespace_platform_apps_creates() -> None:
    wanted = platform_namespaces() | OUTSIDE_APPS
    for rule, excluded in namespace_rules().items():
        assert not wanted - set(excluded) - COVERED.get(rule, set()), rule


def test_the_exclude_list_names_only_namespaces_something_creates() -> None:
    """A stale name (like the old `vault`) would hide a tenant namespace of the same name."""
    wanted = platform_namespaces() | OUTSIDE_APPS
    for rule, excluded in namespace_rules().items():
        assert not set(excluded) - wanted, rule
