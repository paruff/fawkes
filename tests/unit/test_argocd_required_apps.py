"""The Argo CD smoke test's required-app rule (#3150), tested without a cluster."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("smoke_argocd", ROOT / "tests" / "smoke" / "test_argocd.py")
assert _spec and _spec.loader
smoke = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(smoke)


def _app(name: str, sync: str = "Synced", health: str = "Healthy") -> dict:
    return {"metadata": {"name": name}, "status": {"sync": {"status": sync}, "health": {"status": health}}}


def test_without_a_list_every_unhealthy_app_fails() -> None:
    failures, warnings = smoke.gate_result([_app("a"), _app("b", health="Degraded")], None)
    assert failures == {"b": ("Synced", "Degraded")} and warnings == {}


def test_an_unhealthy_optional_app_is_a_warning_not_a_failure() -> None:
    failures, warnings = smoke.gate_result([_app("core"), _app("extra", sync="OutOfSync")], {"core"})
    assert failures == {} and warnings == {"extra": ("OutOfSync", "Healthy")}


def test_a_missing_required_app_fails() -> None:
    failures, _ = smoke.gate_result([_app("core")], {"core", "tekton"})
    assert failures == {"tekton": ("missing", "missing")}


def test_the_list_file_ignores_comments_and_blank_lines(tmp_path: Path) -> None:
    f = tmp_path / "required.txt"
    f.write_text("# header\n\ncore\n  tekton  \n")
    assert smoke.read_required(str(f)) == {"core", "tekton"}
    assert smoke.read_required(None) is None
