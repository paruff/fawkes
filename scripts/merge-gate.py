#!/usr/bin/env python3
"""Fail when any other check on a pull request's commit fails (#3667).

Waits until every other workflow run and code scanning result for the commit has finished, then
exits 1 if one did not pass. One required check can then stand for all of them, including the
workflows whose path filters keep them from reporting on every pull request.

Usage: GITHUB_REPOSITORY=owner/repo GITHUB_RUN_ID=<this run> scripts/merge-gate.py <head sha>
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from collections.abc import Callable
from typing import Any

# This gate, and the hold that waits for a person: review-tier.yml goes red until the owner approves,
# which the ruleset's own review rule covers.
IGNORED = ("merge-gate.yml", "review-tier.yml")
PASSED = ("success", "skipped", "neutral")
LIMIT_SECONDS = 60 * 60
INTERVAL_SECONDS = 20

Item = dict[str, Any]
Snapshot = tuple[list[Item], list[Item]]


def relevant(runs: list[Item], checks: list[Item], self_run_id: int) -> list[Item]:
    """The newest pull request run of each workflow, plus results that code scanning posts itself."""
    newest: dict[Any, Item] = {}
    for run in runs:
        code_scanning = run["path"].startswith("dynamic/github-code-scanning/")
        if run["event"] != "pull_request" and not code_scanning:
            continue
        if run["id"] == self_run_id or run["path"].endswith(IGNORED):
            continue
        seen = newest.get(run["workflow_id"])
        if seen is None or run["run_number"] > seen["run_number"]:
            newest[run["workflow_id"]] = run
    if not newest:
        return []
    # Actions jobs are judged through their run: a job that has not started yet has no check run.
    return [*newest.values(), *(c for c in checks if c["app"]["slug"] != "github-actions")]


def wait_for_checks(
    fetch: Callable[[], Snapshot],
    self_run_id: int,
    limit: float = LIMIT_SECONDS,
    interval: float = INTERVAL_SECONDS,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> int:
    deadline = clock() + limit
    settled = False
    while True:
        try:
            items = relevant(*fetch(), self_run_id)
        except (subprocess.SubprocessError, json.JSONDecodeError) as error:
            print(f"::warning::GitHub API call failed, retrying: {error} {getattr(error, 'stderr', '')}")
            items = []
        waiting = [i["name"] for i in items if i["status"] != "completed"]
        if items and not waiting:
            # Two finished answers in a row: a run can be listed a few seconds after its event.
            if settled:
                return report(items)
            settled = True
        else:
            settled = False
            print(f"waiting for: {', '.join(sorted(waiting)) or 'the first check'}", flush=True)
        if clock() >= deadline:
            print(f"::error::Not finished after {limit / 60:.0f} minutes: {', '.join(waiting) or 'no check found'}")
            return 1
        sleep(interval)


def report(items: list[Item]) -> int:
    failed = 0
    for item in sorted(items, key=lambda i: i["name"]):
        print(f"{item['conclusion']:<16} {item['name']}  {item['html_url']}")
        if item["conclusion"] not in PASSED:
            failed += 1
            print(f"::error::{item['name']}: {item['conclusion']} {item['html_url']}")
    if failed:
        print("Fix the checks above. If you only re-ran one, re-run this job after it passes.")
        return 1
    print(f"All {len(items)} checks passed or were skipped.")
    return 0


def _pages(path: str, key: str) -> list[Item]:
    done = subprocess.run(
        ["gh", "api", "--paginate", "--slurp", path], capture_output=True, text=True, check=True, timeout=120
    )
    return [item for page in json.loads(done.stdout) for item in page[key]]


def main() -> int:
    repo, sha = os.environ["GITHUB_REPOSITORY"], sys.argv[1]

    def fetch() -> Snapshot:
        return (
            _pages(f"repos/{repo}/actions/runs?head_sha={sha}&per_page=100", "workflow_runs"),
            _pages(f"repos/{repo}/commits/{sha}/check-runs?per_page=100", "check_runs"),
        )

    return wait_for_checks(fetch, int(os.environ["GITHUB_RUN_ID"]))


if __name__ == "__main__":
    sys.exit(main())
