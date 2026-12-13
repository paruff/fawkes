"""Tests for .agents/skills/_eval/routing_eval.py (no API calls)."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("routing_eval", ROOT / ".agents/skills/_eval/routing_eval.py")
if _spec is None or _spec.loader is None:
    raise ImportError("cannot load routing_eval.py")
routing_eval = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(routing_eval)

ROUTING = {
    "skills": [
        {"name": "parent", "handles": ["do the broad thing"]},
        {"name": "other", "handles": ["do another thing", "and a third"]},
    ],
    "ambiguities": [{"pair": ["parent", "child"], "prefer": "parent", "rule": "broader scope"}],
}


def test_prompt_lists_skills_phrases_and_ambiguity_rules():
    prompt = routing_eval.build_system_prompt(ROUTING)
    assert "- other: do another thing; and a third" in prompt
    assert "parent vs child: prefer parent (broader scope)" in prompt


def test_parse_choice_accepts_known_names_and_no_skill_only():
    names = {"parent", "other"}
    assert routing_eval.parse_choice(" parent\n", names) == "parent"
    assert routing_eval.parse_choice("NO_SKILL", names) == "NO_SKILL"
    assert routing_eval.parse_choice("ghost", names) is None
    assert routing_eval.parse_choice("", names) is None


def test_run_eval_scores_each_case():
    cases = [
        {"id": "a", "request": "x", "expected_skill": "parent"},
        {"id": "b", "request": "y", "expected_skill": "other"},
        {"id": "c", "request": "z", "expected_skill": "NO_SKILL"},
    ]
    picks = {"x": "parent", "y": "parent", "z": None}
    results = routing_eval.run_eval(cases, lambda req: picks[req])
    assert [r.passed for r in results] == [True, False, False]
    assert results[2].got is None


def test_dry_run_makes_no_api_call(monkeypatch, capsys):
    monkeypatch.chdir(ROOT)
    assert routing_eval.main(["--dry-run"]) == 0
    assert "cases" in capsys.readouterr().out


def test_missing_key_gives_one_line_instruction(monkeypatch, capsys):
    monkeypatch.chdir(ROOT)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(routing_eval.importlib.util, "find_spec", lambda name: object())
    assert routing_eval.main([]) == 2
    assert "ANTHROPIC_API_KEY is not set" in capsys.readouterr().err


def test_missing_sdk_gives_one_line_instruction(monkeypatch, capsys):
    monkeypatch.chdir(ROOT)
    monkeypatch.setattr(routing_eval.importlib.util, "find_spec", lambda name: None)
    assert routing_eval.main([]) == 2
    assert "pip install anthropic" in capsys.readouterr().err


def test_api_error_is_one_line_not_a_traceback(monkeypatch, capsys):
    monkeypatch.chdir(ROOT)
    monkeypatch.setattr(routing_eval, "missing_prereq", lambda: None)
    err = type("BadRequestError", (Exception,), {"__module__": "anthropic"})("credit balance is too low")

    def boom(*_):
        def choose(_req):
            raise err

        return choose

    monkeypatch.setattr(routing_eval, "make_chooser", boom)
    assert routing_eval.main([]) == 2
    assert "credit balance is too low" in capsys.readouterr().err
