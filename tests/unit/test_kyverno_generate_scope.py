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


def test_network_policy_excludes_all_except_fawkes() -> None:
    """NetworkPolicy should apply to fawkes namespace (audit finding #5)."""
    rules = namespace_rules()
    np_excluded = set(rules["generate-namespace-network-policy/generate-default-network-policy"])
    wanted = platform_namespaces() | OUTSIDE_APPS
    # NetworkPolicy should exclude all platform namespaces EXCEPT fawkes
    assert "fawkes" not in np_excluded, "fawkes namespace must get the default-deny NetworkPolicy (audit #5)"
    # But should exclude all other platform namespaces
    for ns in wanted - {"fawkes"}:
        assert ns in np_excluded, f"NetworkPolicy should exclude {ns}"


def test_resource_policies_share_exclude_list() -> None:
    """ResourceQuota, LimitRange, ServiceAccount should share the same exclude list (including fawkes)."""
    rules = namespace_rules()
    rq_excluded = set(rules["generate-namespace-resource-quota/generate-default-quota"])
    lr_excluded = set(rules["generate-namespace-limit-range/generate-default-limit-range"])
    sa_excluded = set(rules["generate-namespace-service-account/generate-platform-service-account"])
    assert rq_excluded == lr_excluded == sa_excluded


def test_resource_policies_exclude_all_platform_namespaces() -> None:
    """Resource policies should exclude all platform namespaces including fawkes."""
    rules = namespace_rules()
    wanted = platform_namespaces() | OUTSIDE_APPS
    for rule_name in [
        "generate-namespace-resource-quota/generate-default-quota",
        "generate-namespace-limit-range/generate-default-limit-range",
        "generate-namespace-service-account/generate-platform-service-account",
    ]:
        excluded = set(rules[rule_name])
        for ns in wanted:
            assert ns in excluded, f"{rule_name} should exclude {ns}"


def test_no_stale_names_in_exclude_lists() -> None:
    """A stale name (like the old `vault`) would hide a tenant namespace of the same name."""
    rules = namespace_rules()
    wanted = platform_namespaces() | OUTSIDE_APPS
    for rule, excluded in rules.items():
        for ns in excluded:
            assert ns in wanted, f"{rule} excludes stale name: {ns}"
