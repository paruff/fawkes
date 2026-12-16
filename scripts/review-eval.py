#!/usr/bin/env python3
"""Score a reviewer's findings against the review eval cases (#3183).

Cases live in tests/review-evals/*.yml: a diff the reviewer should have flagged (a revert
or a bug found after merge), or a clean diff it should leave alone. Run the reviewer on each
case's diff, save its findings as {"<case id>": [{"file", "line", "severity", "summary"}]},
then score them. Re-run whenever the reviewer's prompt or model changes.

A must-flag item is hit when a finding names its file and its summary contains one of the
item's keywords (case-insensitive). On a clean case every finding is a false positive.

Usage: scripts/review-eval.py --findings findings.json [--cases DIR] [--min-recall 1.0]
Prints JSON; exits 1 when recall is below --min-recall.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

DEFAULT_CASES = Path(__file__).resolve().parents[1] / "tests" / "review-evals"


def score_case(case: dict, findings: list[dict]) -> dict:
    """Score one case: recall over its must_flag items, plus findings raised on a clean case."""
    items = case["must_flag"]
    missed = []
    for item in items:
        keys = [k.lower() for k in item["any_of"]]
        hit = any(f["file"] == item["file"] and any(k in f["summary"].lower() for k in keys) for f in findings)
        if not hit:
            missed.append(item["file"])
    hits = len(items) - len(missed)
    return {
        "id": case["id"],
        "hits": hits,
        "total": len(items),
        "recall": hits / len(items) if items else 1.0,
        "missed": missed,
        "false_positives": len(findings) if not items else 0,
    }


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--findings", required=True, type=Path)
    ap.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    ap.add_argument("--min-recall", type=float, default=1.0)
    args = ap.parse_args(argv)

    findings = json.loads(args.findings.read_text(encoding="utf-8"))
    results = []
    for path in sorted(args.cases.glob("*.yml")):
        case = yaml.safe_load(path.read_text(encoding="utf-8"))
        results.append(score_case(case, findings.get(case["id"], [])))
    hits = sum(r["hits"] for r in results)
    total = sum(r["total"] for r in results)
    recall = hits / total if total else 1.0
    print(
        json.dumps(
            {
                "recall": recall,
                "false_positives": sum(r["false_positives"] for r in results),
                "cases": results,
            },
            indent=2,
        )
    )
    return 0 if recall >= args.min_recall else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
