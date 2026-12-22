#!/usr/bin/env python3
"""Prove an alert leaves Alertmanager for Slack and resolves (#3486, task 5).

Posts a test alert (alertname FawkesAlertDeliveryCheck, test="true", severity warning, so it routes to
the platform-team receiver and #platform-alerts) to Alertmanager's API, then waits for its Slack
notification counter, alertmanager_notifications_total{integration="slack"}, to move with no rise in
alertmanager_notifications_failed_total{integration="slack"}. That shows Slack accepted the message,
with no Slack token (plan decision D4). It then resolves the alert and waits for the resolved
notification the same way. The alert is resolved even when the check fails.

A real alert sent at the same moment can also move the counter; the unique alertname keeps the test
alert in its own group, but the counter can't tell the two apart.

Reach Alertmanager with `kubectl port-forward -n monitoring svc/<alertmanager service> 9093` and pass
--url http://localhost:9093. With --junit, writes one test case per step for scripts/write-suite-report.py.
Exits 0 when both steps pass, 1 otherwise.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

FIRED = "test alert reaches Slack"
RESOLVED = "test alert resolves in Slack"
SAMPLE = re.compile(r"^(alertmanager_notifications(?:_failed)?_total)\{([^}]*)\}\s+(\S+)$")


class Unreachable(Exception):
    """Alertmanager did not answer."""


def slack_counts(url: str) -> tuple[float, float]:
    """Slack notifications sent and failed so far, summed over receivers."""
    try:
        with urllib.request.urlopen(f"{url}/metrics", timeout=10) as resp:
            text = resp.read().decode()
    except (urllib.error.URLError, OSError) as exc:
        raise Unreachable(f"could not read {url}/metrics: {exc}") from exc
    sent = failed = 0.0
    for line in text.splitlines():
        match = SAMPLE.match(line.strip())
        if not match or 'integration="slack"' not in match.group(2):
            continue
        if match.group(1).endswith("_failed_total"):
            failed += float(match.group(3))
        else:
            sent += float(match.group(3))
    return sent, failed


def post_alert(url: str, labels: dict[str, str], starts: dt.datetime, ends: dt.datetime) -> None:
    alert = {
        "labels": labels,
        "annotations": {
            "summary": "Fawkes alert delivery check",
            "description": "Test alert from the scheduled recovery check (#3486). It resolves on its own; no action needed.",
        },
        "startsAt": starts.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "endsAt": ends.isoformat(timespec="seconds").replace("+00:00", "Z"),
    }
    req = urllib.request.Request(
        f"{url}/api/v2/alerts",
        data=json.dumps([alert]).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10):
            pass
    except (urllib.error.URLError, OSError) as exc:
        raise Unreachable(f"could not post the test alert to {url}: {exc}") from exc


def wait_for_notification(
    url: str, sent: float, failed: float, timeout: float, poll: float
) -> tuple[str | None, float]:
    """None and the new sent count once a notification goes out, or a failure message."""
    deadline = time.monotonic() + timeout
    while True:
        now_sent, now_failed = slack_counts(url)
        if now_failed > failed:
            return f"Alertmanager's Slack notification failed ({now_failed - failed:g} new failures)", now_sent
        if now_sent > sent:
            return None, now_sent
        if time.monotonic() >= deadline:
            return f"no Slack notification within {timeout:g}s", now_sent
        time.sleep(poll)


def write_junit(path: Path, results: dict[str, str | None]) -> None:
    failures = sum(1 for msg in results.values() if msg)
    suite = ET.Element("testsuite", name="alert-delivery", tests=str(len(results)), failures=str(failures))
    for name, msg in results.items():
        case = ET.SubElement(suite, "testcase", classname="recovery.alerts", name=name)
        if msg:
            ET.SubElement(case, "failure", message=msg)
    root = ET.Element("testsuites")
    root.append(suite)
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def check(url: str, run_id: str, timeout: float, poll: float) -> dict[str, str | None]:
    labels = {
        "alertname": "FawkesAlertDeliveryCheck",
        "severity": "warning",
        "test": "true",
        "run_id": run_id,
    }
    results: dict[str, str | None] = {}
    fired = False
    try:
        sent, failed = slack_counts(url)
        start = dt.datetime.now(dt.timezone.utc)
        post_alert(url, labels, start, start + dt.timedelta(hours=1))
        fired = True
        results[FIRED], sent = wait_for_notification(url, sent, failed, timeout, poll)
        _, failed = slack_counts(url)
    except Unreachable as exc:
        results.setdefault(FIRED, str(exc))
    finally:
        if fired:
            try:
                post_alert(url, labels, start, dt.datetime.now(dt.timezone.utc))
            except Unreachable as exc:
                results[RESOLVED] = str(exc)
    if RESOLVED not in results:
        if results[FIRED]:
            results[RESOLVED] = "not checked: the firing notification did not arrive"
        else:
            try:
                results[RESOLVED], _ = wait_for_notification(url, sent, failed, timeout, poll)
            except Unreachable as exc:
                results[RESOLVED] = str(exc)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", required=True, help="Alertmanager base URL, e.g. http://localhost:9093")
    parser.add_argument("--run-id", required=True, help="Put on the alert so a run's message can be found")
    parser.add_argument("--timeout", type=float, default=600, help="Seconds to wait for each notification")
    parser.add_argument("--poll", type=float, default=10, help="Seconds between metric reads")
    parser.add_argument("--junit", type=Path, help="Write a JUnit file here")
    args = parser.parse_args(argv)

    results = check(args.url.rstrip("/"), args.run_id, args.timeout, args.poll)
    for name, msg in results.items():
        print(f"{'FAIL' if msg else 'PASS'}: {name}" + (f": {msg}" if msg else ""))
    if args.junit:
        write_junit(args.junit, results)
    return 1 if any(results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
