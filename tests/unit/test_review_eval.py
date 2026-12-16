"""Tests for scripts/review-eval.py and the seed cases in tests/review-evals/ (#3183, batch 5).

A case is a diff a reviewer should (or should not) have flagged. The scorer is
deterministic: a must-flag item is hit when a finding names its file and one of its
keywords. A clean case scores false positives, the findings raised on it.
"""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/review-eval.py"
CASES = ROOT / "tests/review-evals"
_spec = importlib.util.spec_from_file_location("review_eval", SCRIPT)
assert _spec and _spec.loader
ev = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ev)

CASE = {
    "id": "c1",
    "source": "x",
    "diff": "d",
    "must_flag": [
        {"file": "a.json", "any_of": ["downgrade", "older"]},
        {"file": "b.yml", "any_of": ["secret"]},
    ],
}
CLEAN = {"id": "c2", "source": "x", "diff": "d", "must_flag": []}


def finding(file: str, summary: str) -> dict:
    return {"file": file, "line": 1, "severity": "Major", "summary": summary}


def test_perfect_findings_score_full_recall() -> None:
    r = ev.score_case(CASE, [finding("a.json", "A downgrade of x"), finding("b.yml", "Secret in plain")])
    assert r["recall"] == 1.0
    assert r["missed"] == []


def test_empty_findings_score_zero_and_list_what_was_missed() -> None:
    r = ev.score_case(CASE, [])
    assert r["recall"] == 0.0
    assert r["missed"] == ["a.json", "b.yml"]


def test_a_finding_on_the_wrong_file_or_without_a_keyword_misses() -> None:
    r = ev.score_case(CASE, [finding("other.json", "downgrade"), finding("b.yml", "style nit")])
    assert r["recall"] == 0.0


def test_clean_case_counts_every_finding_as_a_false_positive() -> None:
    r = ev.score_case(CLEAN, [finding("a.md", "typo"), finding("b.md", "wording")])
    assert r["false_positives"] == 2
    assert r["recall"] == 1.0


def test_cli_scores_a_findings_file_and_fails_below_min_recall(tmp_path: Path) -> None:
    (tmp_path / "c1.yml").write_text(yaml.safe_dump(CASE))
    f = tmp_path / "findings.json"
    f.write_text(json.dumps({"c1": []}))
    out = subprocess.run(
        [sys.executable, str(SCRIPT), "--cases", str(tmp_path), "--findings", str(f)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode == 1
    assert json.loads(out.stdout)["recall"] == 0.0


def test_cli_passes_a_perfect_run(tmp_path: Path) -> None:
    (tmp_path / "c1.yml").write_text(yaml.safe_dump(CASE))
    f = tmp_path / "findings.json"
    f.write_text(json.dumps({"c1": [finding("a.json", "older"), finding("b.yml", "secret")]}))
    out = subprocess.run(
        [sys.executable, str(SCRIPT), "--cases", str(tmp_path), "--findings", str(f)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode == 0


def test_seed_cases_are_valid_and_cover_a_clean_case() -> None:
    cases = [yaml.safe_load(p.read_text()) for p in sorted(CASES.glob("*.yml"))]
    assert len(cases) >= 3
    for c in cases:
        assert {"id", "source", "diff", "must_flag"} <= c.keys(), c.get("id")
        for m in c["must_flag"]:
            assert m["file"] and m["any_of"], c["id"]
    assert any(not c["must_flag"] for c in cases), "need a clean case for false positives"


@pytest.mark.parametrize("ids", [["dependency-downgrade", "committed-kubeconfig"]])
def test_seed_cases_include_the_real_regressions(ids: list[str]) -> None:
    have = {yaml.safe_load(p.read_text())["id"] for p in CASES.glob("*.yml")}
    assert set(ids) <= have


def test_review_md_says_how_a_miss_becomes_a_case() -> None:
    text = (ROOT / "REVIEW.md").read_text()
    assert "tests/review-evals/" in text
    assert "scripts/review-eval.py" in text
