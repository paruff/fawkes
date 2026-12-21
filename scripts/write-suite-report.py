#!/usr/bin/env python3
"""Write one nightly suite's result as the status page's report (#3417).

Reads the suite's JUnit file, or the golden path plane reports it wrote, and writes
reports/suite-<suite>-<environment>-<finished>.json in the shape scripts/generate-platform-status.sh reads
(docs/ai-sdlc/platform-status-all-suites/plan.md). A run that tested nothing (no results, or pytest exit 2 to 5)
is written as an error, so it shows red, not green.
"""

from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path

ENVIRONMENTS = ("k3s-lan", "dev", "staging")


def counts(junit: Path) -> tuple[int, int, int]:
    """Passed, failed (failures and errors) and skipped test cases; zeros when there is no readable file."""
    try:
        root = ET.parse(junit).getroot()
    except (OSError, ET.ParseError):
        return 0, 0, 0
    passed = failed = skipped = 0
    for case in root.iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            failed += 1
        elif case.find("skipped") is not None:
            skipped += 1
        else:
            passed += 1
    return passed, failed, skipped


def plane_counts(folder: Path) -> tuple[int, int, int]:
    """Passed and failed checks summed over the golden path plane reports in folder (they have no skips)."""
    passed = failed = 0
    for f in sorted(folder.glob("golden-path-*-validation-*.json")):
        try:
            summary = json.loads(f.read_text()).get("summary", {})
        except (OSError, ValueError):
            continue
        passed += int(summary.get("passed", 0) or 0)
        failed += int(summary.get("failed", 0) or 0)
    return passed, failed, 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--suite", required=True)
    p.add_argument("--environment", required=True)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--junit", type=Path, help="the suite's JUnit file")
    source.add_argument("--plane-reports", type=Path, help="a folder of golden-path-*-validation-*.json reports")
    p.add_argument("--run-url", default="")
    p.add_argument("--started-at", default="")
    p.add_argument("--finished-at", default="")
    p.add_argument("--pytest-exit", type=int, default=None)
    p.add_argument("--out-dir", type=Path, default=Path("reports"))
    a = p.parse_args()
    if a.environment not in ENVIRONMENTS:
        print(f"unknown environment {a.environment!r}; use one of {', '.join(ENVIRONMENTS)}", file=sys.stderr)
        return 2

    finished = a.finished_at or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    passed, failed, skipped = counts(a.junit) if a.junit else plane_counts(a.plane_reports)
    if passed + failed == 0 or (a.pytest_exit is not None and 2 <= a.pytest_exit <= 5):
        conclusion = "error"
    elif failed:
        conclusion = "failure"
    else:
        conclusion = "success"

    report = {
        "suite": a.suite,
        "environment": a.environment,
        "run_url": a.run_url,
        "started_at": a.started_at or finished,
        "finished_at": finished,
        "conclusion": conclusion,
        "summary": {"total": passed + failed + skipped, "passed": passed, "failed": failed, "skipped": skipped},
    }
    a.out_dir.mkdir(parents=True, exist_ok=True)
    stamp = finished.replace(":", "").replace("-", "")
    out = a.out_dir / f"suite-{a.suite}-{a.environment}-{stamp}.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"{out}: {conclusion} ({passed} passed, {failed} failed, {skipped} skipped)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
