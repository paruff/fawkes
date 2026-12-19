"""Kyverno runs on every cluster, and its policies wait for their own change (#3058).

The engine comes first: platform/policies/ holds Enforce rules and namespace
generate policies (#3250) that must not switch on in the same change.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APPSET = ROOT / "platform" / "bootstrap" / "platform-applicationset.yaml"
KYVERNO_APP = ROOT / "platform" / "apps" / "kyverno" / "kyverno-application.yaml"
CONTROLLERS = ("admissionController", "backgroundController", "reportsController", "cleanupController")


def _generator_paths() -> list[str]:
    appset = yaml.safe_load(APPSET.read_text())
    paths: list[str] = []
    for gen in appset["spec"]["generators"]:
        for inner in gen.get("matrix", {}).get("generators", []):
            paths += [f["path"] for f in inner.get("git", {}).get("files", [])]
    return paths


def _kyverno_values() -> dict:
    app = yaml.safe_load(KYVERNO_APP.read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])


def test_platform_applicationset_deploys_the_kyverno_engine() -> None:
    assert "platform/apps/kyverno/kyverno-application.yaml" in _generator_paths()


def test_kyverno_policies_are_not_deployed_with_the_engine() -> None:
    assert "platform/apps/kyverno/kyverno-policies-application.yaml" not in _generator_paths()


def test_kyverno_chart_is_pinned() -> None:
    app = yaml.safe_load(KYVERNO_APP.read_text())
    assert app["spec"]["source"]["chart"] == "kyverno"
    assert app["spec"]["source"]["targetRevision"] == "3.9.2"


def test_every_kyverno_controller_has_resource_limits() -> None:
    values = _kyverno_values()
    for name in CONTROLLERS:
        limits = values[name]["container"]["resources"]["limits"]
        assert limits.get("cpu") and limits.get("memory"), f"{name} has no limits"


def test_kyverno_skips_its_own_and_system_namespaces() -> None:
    excluded = _kyverno_values()["config"]["webhooks"]["namespaceSelector"]["matchExpressions"][0]["values"]
    assert {"kube-system", "kyverno"} <= set(excluded)
