"""The LAN's smoke exemptions are named once, match the preflight, and warn instead of hiding (#3447)."""

import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("lan_scope", ROOT / "tests/smoke/lan_scope.py")
assert _SPEC and _SPEC.loader
lan_scope = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lan_scope)


def preflight_default(variable: str) -> set[str]:
    match = re.search(
        rf'{variable}=" \$\{{PREFLIGHT_{variable}-([^}}]*)\}} "', (ROOT / "scripts/preflight.sh").read_text()
    )
    assert match, variable
    return set(match[1].split())


def test_lan_optional_secrets_are_the_preflights() -> None:
    assert set(lan_scope.LAN_OPTIONAL_SECRETS) == preflight_default("LAN_OPTIONAL_SECRETS") | preflight_default(
        "OPTIONAL_SECRETS"
    )


def test_every_exemption_says_why() -> None:
    for table in (lan_scope.LAN_OPTIONAL_SECRETS, lan_scope.LAN_OPTIONAL_CERTIFICATES):
        assert all(reason.strip() for reason in table.values())


def test_off_the_lan_nothing_is_exempt(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("REQUIRED_APPS_FILE", raising=False)
    names = ["argocd/argocd-github-oauth", "fawkes/other"]
    assert lan_scope.split(names, lan_scope.LAN_OPTIONAL_SECRETS) == names


def test_on_the_lan_an_exempt_name_warns_and_the_rest_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REQUIRED_APPS_FILE", str(ROOT / "scripts/lib/lan-required-apps.txt"))
    with pytest.warns(UserWarning, match="argocd/argocd-github-oauth"):
        failures = lan_scope.split(["argocd/argocd-github-oauth", "fawkes/other"], lan_scope.LAN_OPTIONAL_SECRETS)
    assert failures == ["fawkes/other"]


def test_required_apps_come_from_the_lan_list(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("REQUIRED_APPS_FILE", raising=False)
    assert lan_scope.required_apps() is None
    monkeypatch.setenv("REQUIRED_APPS_FILE", str(ROOT / "scripts/lib/lan-required-apps.txt"))
    required = lan_scope.required_apps()
    assert required and "tekton" in required and "python-fawkes-path" not in required


def test_on_the_lan_an_optional_applications_target_is_exempt(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REQUIRED_APPS_FILE", str(ROOT / "scripts/lib/lan-required-apps.txt"))
    apps = {"nodejs-fawkes-path", "tekton"}
    exempt = lan_scope.not_required_apps(["nodejs-fawkes-path", "monitoring/tekton", "other"], apps)
    assert set(exempt) == {"nodejs-fawkes-path"}
    assert all(exempt.values())


def test_off_the_lan_no_application_is_exempt(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("REQUIRED_APPS_FILE", raising=False)
    assert lan_scope.not_required_apps(["nodejs-fawkes-path"], {"nodejs-fawkes-path"}) == {}
