"""Tests for scripts/review-rounds.py (#3183, batch 4).

Each agent review ends with `<!-- fawkes-review round=N head=SHA -->`. The script reads
the PR's comment bodies and says which round to run and which commit to review from.
Round 1 reviews the whole PR; rounds 2 and 3 only the commits after the last marker;
round 4 is refused.
"""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/review-rounds.py"
_spec = importlib.util.spec_from_file_location("review_rounds", SCRIPT)
assert _spec and _spec.loader
rounds = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rounds)


def marker(n: int, sha: str) -> str:
    return f"Verdict: Clean\n\n<!-- fawkes-review round={n} head={sha} -->"


def test_no_markers_is_round_one_over_the_whole_pr() -> None:
    plan = rounds.plan(["looks good to me", "thanks"])
    assert plan == {"round": 1, "since": None, "stop": False}


def test_one_marker_makes_round_two_since_its_head() -> None:
    plan = rounds.plan([marker(1, "aaa111")])
    assert plan == {"round": 2, "since": "aaa111", "stop": False}


def test_three_markers_makes_round_four_and_stops() -> None:
    plan = rounds.plan([marker(1, "aaa111"), marker(2, "bbb222"), marker(3, "ccc333")])
    assert plan["round"] == 4
    assert plan["stop"] is True


def test_since_is_the_head_of_the_highest_round_not_the_latest_comment() -> None:
    comments = [marker(2, "bbb222"), marker(1, "aaa111")]
    assert rounds.plan(comments)["since"] == "bbb222"


def test_a_comment_with_a_marker_in_prose_text_counts_once() -> None:
    comments = [marker(1, "aaa111") + "\n\n" + marker(1, "aaa111")]
    assert rounds.plan(comments)["round"] == 2


def test_malformed_marker_is_ignored() -> None:
    comments = ["<!-- fawkes-review round=x head= -->", "<!-- fawkes-review round=1 -->"]
    assert rounds.plan(comments)["round"] == 1


def test_cli_prints_json_and_exits_zero_for_round_two(tmp_path: Path) -> None:
    f = tmp_path / "c.json"
    f.write_text(json.dumps([marker(1, "aaa111")]))
    out = subprocess.run(
        [sys.executable, str(SCRIPT), "--comments-file", str(f)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode == 0
    assert json.loads(out.stdout) == {"round": 2, "since": "aaa111", "stop": False}


def test_cli_exits_two_with_the_message_at_round_four(tmp_path: Path) -> None:
    f = tmp_path / "c.json"
    f.write_text(json.dumps([marker(1, "a1"), marker(2, "b2"), marker(3, "c3")]))
    out = subprocess.run(
        [sys.executable, str(SCRIPT), "--comments-file", str(f)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode == 2
    assert "reconsider the approach" in out.stderr


def test_the_review_command_runs_the_script_first() -> None:
    text = (ROOT / ".agents/commands/sdlc/review.md").read_text()
    assert "scripts/review-rounds.py" in text
    assert "fawkes-review round=" in text
