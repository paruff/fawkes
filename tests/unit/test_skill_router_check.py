"""Tests for .agents/skills/_lint/check_router.py (pure data checks)."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("check_router", ROOT / ".agents/skills/_lint/check_router.py")
if _spec is None or _spec.loader is None:
    raise ImportError("cannot load check_router.py")
check_router = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_router)

ROUTING = {
    "skills": [
        {"name": "parent", "handles": ["do the broad thing now"], "subsumes": ["child"]},
        {"name": "child", "handles": ["do the narrow thing"], "subsumes": []},
        {"name": "other", "handles": ["do another thing"], "subsumes": []},
    ],
    "ambiguities": [{"pair": ["parent", "child"], "prefer": "parent"}],
}


def test_valid_data_has_no_errors():
    cases = [{"id": "c1", "expected_skill": "parent", "matched_phrases": ["broad thing"]}]
    assert check_router.check(ROUTING, cases, {"parent", "other"}) == []


def test_router_skill_without_skill_md_or_parent_fails():
    errors = check_router.check(ROUTING, [], {"parent"})
    assert any("'other'" in e for e in errors)


def test_unknown_expected_skill_fails():
    cases = [{"id": "c1", "expected_skill": "ghost", "matched_phrases": []}]
    assert any("ghost" in e for e in check_router.check(ROUTING, cases, {"parent", "other"}))


def test_phrase_not_in_handles_fails():
    cases = [{"id": "c1", "expected_skill": "parent", "matched_phrases": ["not a handle"]}]
    assert any("not a handle" in e for e in check_router.check(ROUTING, cases, {"parent", "other"}))


def test_prefer_outside_pair_fails():
    bad = {**ROUTING, "ambiguities": [{"pair": ["parent", "child"], "prefer": "other"}]}
    assert any("prefer" in e for e in check_router.check(bad, [], {"parent", "other"}))


def test_duplicate_skill_name_fails():
    dup = {**ROUTING, "skills": [*ROUTING["skills"], {"name": "other", "handles": ["x"], "subsumes": []}]}
    assert any("duplicate" in e and "'other'" in e for e in check_router.check(dup, [], {"parent", "other"}))


def test_real_router_data_is_consistent():
    routing = check_router.load(ROOT / ".agents/skills/skill-router/routing.yaml")
    cases = check_router.load(ROOT / ".agents/skills/skill-router/tests/routing_cases.yaml")["test_cases"]
    names = check_router.skill_names(ROOT / ".agents/skills")
    assert check_router.check(routing, cases, names) == []
