"""Tests for scripts/skills-used-trailer.py (#3060).

The fixture is synthetic: its rows copy the shape Claude Code 2.1.358 writes to
~/.claude/projects/<project>/<session>.jsonl, with invented content.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/skills-used-trailer.py"
FIXTURE = ROOT / "tests/fixtures/claude-code-transcript.jsonl"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False)


def test_three_calls_with_one_repeat_print_two_names_sorted() -> None:
    result = run(str(FIXTURE))
    assert result.returncode == 0, result.stderr
    assert result.stdout == "Skills-Used: commit-message-format, superpowers:test-driven-development\n"


def test_no_skill_calls_prints_none(tmp_path: Path) -> None:
    rows = FIXTURE.read_text(encoding="utf-8").splitlines(keepends=True)
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("".join(row for row in rows if '"name":"Skill"' not in row), encoding="utf-8")
    result = run(str(transcript))
    assert result.returncode == 0, result.stderr
    assert result.stdout == "Skills-Used: none\n"


# A file the script can't read must never look like a session that used no skills (spec.md, D4).
@pytest.mark.parametrize(
    "content",
    [None, "not json\n", "", json.dumps({"type": "user"}) + "\n"],
    ids=["missing", "not-json", "empty", "no-assistant-row"],
)
def test_unreadable_file_exits_non_zero_with_a_message(tmp_path: Path, content: str | None) -> None:
    transcript = tmp_path / "session.jsonl"
    if content is not None:
        transcript.write_text(content, encoding="utf-8")
    result = run(str(transcript))
    assert result.returncode == 1
    assert result.stdout == ""
    assert f"cannot read {transcript}" in result.stderr
