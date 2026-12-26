#!/usr/bin/env python3
"""Keep one GitHub issue per red nightly suite (#3419).

Usage: nightly-issues.py <owner/repo> <history/ of the platform-status branch>

For each suite, takes its newest finished nightly run on main (scheduled or started by hand; a run that follows a
Terraform apply is not a night) and the report that run left in the status page's history:

- red (the run failed, or its report did): opens the suite's issue, or comments on the open one
- green (the run passed and so did its report): closes the open issue
- anything else (no run, cancelled, skipped, or no report from a suite that writes one): changes nothing

A hidden marker records each run, so it is reported once. Only issues that github-actions[bot] opened are touched.
Issues carry check names and counts, never log lines or messages.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, NamedTuple
from urllib.parse import quote

BOT = "github-actions[bot]"
LABEL = "nightly-red"
SUITE_MARKER = "<!-- nightly-suite: {} -->"
RUN_MARKER = re.compile(r"<!-- nightly-run: (\d+)/(\d+) -->")


class Suite(NamedTuple):
    name: str
    file: str
    reports: bool = True  # writes a suite report, so a green run without one proves nothing


SUITES = (
    Suite("golden-path-verification", "golden-path-verification.yml"),
    Suite("aks-smoke", "aks-smoke-tests.yml"),
    Suite("release-gate-lan", "release-gate-lan.yml"),
    Suite("lan-smoke-report", "lan-smoke-report.yml"),
    Suite("golden-path-acceptance", "golden-path-acceptance-tests.yml"),
    Suite("member-journeys", "member-journeys-aks.yml", reports=False),
    Suite("recovery-checks", "recovery-checks.yml"),
)


class GitHub(NamedTuple):
    """The repository's REST API through the gh CLI."""

    repo: str

    def send(self, method: str, path: str, body: dict[str, Any] | None = None) -> Any:
        args = ["gh", "api", "--method", method, f"repos/{self.repo}/{path}", *(["--input", "-"] if body else [])]
        done = subprocess.run(args, input=json.dumps(body), capture_output=True, text=True, check=False)
        if done.returncode:
            raise RuntimeError(f"{method} {path}: {done.stderr.strip()}")
        return json.loads(done.stdout or "null")

    def get(self, path: str) -> Any:
        return self.send("GET", path)


def get_all(client: Any, path: str) -> list[dict[str, Any]]:
    """Every page of a list."""
    items: list[dict[str, Any]] = []
    page = 0
    while len(items) == 100 * page:
        page += 1
        items += client.get(f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
    return items


def newest_run(client: Any, suite: Suite) -> dict[str, Any] | None:
    found = client.get(f"actions/workflows/{suite.file}/runs?branch=main&status=completed&per_page=100")
    return next((r for r in found["workflow_runs"] if r["event"] in ("schedule", "workflow_dispatch")), None)


def report_of(history: Path, suite: Suite, run: dict[str, Any]) -> dict[str, Any] | None:
    """The newest report this attempt of the run left; None if it left none."""
    reports = [json.loads(f.read_text()) for f in sorted(history.glob(f"*/suite-{suite.name}-*.json"))]
    mine = [r for r in reports if r["run_url"].endswith(f"/{run['id']}") and r["finished_at"] >= run["run_started_at"]]
    return mine[-1] if mine else None


def verdict(suite: Suite, run: dict[str, Any], report: dict[str, Any] | None) -> str:
    if run["conclusion"] not in ("success", "failure", "timed_out"):
        return "no data"
    if run["conclusion"] != "success" or (report and report["conclusion"] != "success"):
        return "red"
    return "green" if report or not suite.reports else "no data"


def failing(client: Any, history: Path, suite: Suite, run: dict[str, Any]) -> list[str]:
    """Names of the failing golden path checks, then of the failing job steps. Names only, never messages."""
    names = []
    if suite.name == "golden-path-verification":
        start, end = (re.sub(r"\D", "", run[key]) for key in ("run_started_at", "updated_at"))  # YYYYMMDDHHMMSS
        for path in sorted(history.glob("*/golden-path-*.json")):
            if start <= re.sub(r"\D", "", path.name)[-14:] <= end:
                plane = path.name.removeprefix("golden-path-").partition("-validation-")[0]
                report = json.loads(path.read_text())
                checks = report.get("results") or report.get("tests", [])  # the admission plane calls them tests
                names += [f"{plane}: {c['name']}" for c in checks if c["status"] == "FAIL"]
    for job in client.get(f"actions/runs/{run['id']}/jobs?per_page=100")["jobs"]:
        if job["conclusion"] in ("failure", "timed_out"):
            steps = [s["name"] for s in job.get("steps", []) if s["conclusion"] == "failure"]
            names += [f"{job['name']}: {step}" for step in steps] or [job["name"]]
    return names


def red_text(suite: Suite, run: dict[str, Any], report: dict[str, Any] | None, names: list[str]) -> str:
    where = f" on {report['environment']}" if report else ""
    link = f"[run {run['id']}]({run['html_url']})"
    lines = [f"The nightly suite **{suite.name}** is red{where}: {link}.", ""]
    if report:
        counts = f"{report['summary']['failed']} of {report['summary']['total']} checks failed."
        lines += ["It tested nothing." if report["conclusion"] == "error" else counts, ""]
    if names:  # in code, so a name can't mention anyone or add markup
        lines += ["Failing:", "", *(f"- `{' '.join(n.replace('`', chr(39)).split())}`" for n in names), ""]
    return "\n".join(lines)


def last_run(client: Any, issue: dict[str, Any]) -> tuple[int, int]:
    """The newest run (id, attempt) the workflow recorded in an issue."""
    comments = get_all(client, f"issues/{issue['number']}/comments")
    texts = [issue["body"], *(c["body"] for c in comments if c["user"]["login"] == BOT)]
    return max(((int(m[1]), int(m[2])) for text in texts for m in RUN_MARKER.finditer(text)), default=(0, 0))


def update_suite(client: Any, history: Path, suite: Suite, issues: list[dict[str, Any]]) -> str:
    run = newest_run(client, suite)
    if run is None:
        return "no data (no finished nightly run)"
    report = report_of(history, suite, run)
    state = verdict(suite, run, report)
    if state == "no data":
        return f"no data ({run['conclusion']}, {'a' if report else 'no'} report)"

    marker, note = f"<!-- nightly-run: {run['id']}/{run['run_attempt']} -->", SUITE_MARKER.format(suite.name)
    mine = [i for i in issues if i["user"]["login"] == BOT and note in (i["body"] or "")]
    this_run = (run["id"], run["run_attempt"])
    open_issues = [i for i in mine if i["state"] == "open"]
    is_open = [i["number"] for i in open_issues]
    # With none open, the newest closed one: a person may have closed it while the suite was still red.
    seen = {i["number"]: last_run(client, i) for i in open_issues or mine[:1]}

    if state == "green":
        # Every open one, in case one red run opened two (#3731, #3735).
        closing = [number for number in is_open if seen[number] < this_run]
        for number in closing:
            client.send("PATCH", f"issues/{number}", {"state": "closed", "state_reason": "completed"})
            text = f"Green again: [run {run['id']}]({run['html_url']}). Closing.\n\n{marker}"
            client.send("POST", f"issues/{number}/comments", {"body": text})
        return "green" + "".join(f", closed #{number}" for number in closing)

    if seen and max(seen.values()) >= this_run:
        return f"red, already on #{max(seen, key=lambda number: seen[number])}"
    text = f"{red_text(suite, run, report, failing(client, history, suite, run))}\n{marker}"
    if is_open:
        client.send("POST", f"issues/{min(is_open)}/comments", {"body": text})
        return f"red, commented on #{min(is_open)}"
    if LABEL not in {label["name"] for label in get_all(client, "labels")}:
        client.send("POST", "labels", {"name": LABEL, "color": "b60205", "description": "A nightly suite is red"})
    note += "\n\nEach new red run adds a comment here. The next green night closes this issue."
    body = {"title": f"Nightly red: {suite.name}", "body": f"{text}\n{note}", "labels": [LABEL]}
    client.send("POST", "issues", body)
    return "red, opened an issue"


def sweep(client: Any, history: Path) -> int:
    """Update every suite's issue. Returns 1 if any suite could not be read; the others are still updated."""
    # By author, not by label: GitHub's label search left out #3731 for hours after it opened.
    issues = [i for i in get_all(client, f"issues?creator={quote(BOT)}&state=all") if "pull_request" not in i]
    failed = 0
    for suite in SUITES:
        try:
            print(f"{suite.name}: {update_suite(client, history, suite, issues)}")
        except (RuntimeError, OSError, ValueError, KeyError, TypeError) as error:
            failed = 1
            print(f"::error::{suite.name}: {type(error).__name__}: {error}")
    return failed


if __name__ == "__main__":
    sys.exit(sweep(GitHub(sys.argv[1]), Path(sys.argv[2])))
