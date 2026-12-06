"""Tests for .agents/skills/_lint/check.py section detection."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("skill_check", ROOT / ".agents/skills/_lint/check.py")
if _spec is None or _spec.loader is None:
    raise ImportError("cannot load check.py")
skill_check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(skill_check)

PATH = Path(".agents/skills/demo/SKILL.md")


def process_errors(body: str) -> list[str]:
    return [e for e in skill_check.validate_body(body, {}, PATH) if "process" in e.lower()]


def test_two_numbered_steps_pass():
    assert process_errors("## Process\n\n1. one\n2. two\n") == []


def test_one_step_fails():
    assert any("at least 2" in e for e in process_errors("## Process\n\n1. only\n"))


def test_comment_inside_code_fence_does_not_end_the_section():
    body = "## Process\n\n1. one\n\n```yaml\n# a comment\nkey: v\n```\n\n2. two\n"
    assert process_errors(body) == []


def test_steps_inside_a_code_fence_do_not_count():
    body = "## Process\n\n```\n1. fake\n2. fake\n```\n"
    assert any("at least 2" in e for e in process_errors(body))


def test_next_real_heading_still_ends_the_section():
    body = "## Process\n\n1. one\n\n## Other\n\n2. not a process step\n"
    assert any("at least 2" in e for e in process_errors(body))
