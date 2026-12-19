"""Regression tests for the generated default-deny NetworkPolicy (audit 2026-12-18)."""

from pathlib import Path

import yaml


def test_generated_network_policy_covers_app_namespaces() -> None:
    policy = next(d for d in yaml.safe_load_all(Path("platform/policies/generation-policies.yaml").read_text()) if d)
    rule = next(r for r in policy["spec"]["rules"] if r["name"] == "generate-default-network-policy")
    names = rule["exclude"]["any"][0]["resources"]["names"]
    assert "fawkes" not in names, "the main app namespace must not be exempt"
    assert "vault" not in names, "Vault was replaced by OpenBao (ADR-037)"
