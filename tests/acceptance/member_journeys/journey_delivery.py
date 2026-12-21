"""Push a change to the journey service and wait for the golden path to carry it to staging.

The push is a one-line marker file on the service's main branch (GitHub contents API), so each nightly run makes
exactly one real commit. The waits reuse the plane checks the nightly verification already runs
(scripts/validate-golden-path-<plane>.sh --expect-sha), so the journey and the planes judge a commit the same way.
"""

from __future__ import annotations

import base64
import os
import subprocess
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
MARKER = ".journey/last-run.txt"
TIMEOUT = 20


def push_marker(repo: str, token: str, api: str = "https://api.github.com", now: datetime | None = None) -> str:
    """Commit the run's time to MARKER on repo's default branch; return the new commit's SHA."""
    stamp = (now or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ")
    url = f"{api.rstrip('/')}/repos/{repo}/contents/{MARKER}"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    current = requests.get(url, headers=headers, timeout=TIMEOUT)
    body = {
        "message": f"chore(journey): nightly member journey run {stamp}",
        "content": base64.b64encode(f"{stamp}\n".encode()).decode(),
    }
    if current.status_code == 200:
        body["sha"] = current.json()["sha"]
    elif current.status_code != 404:
        current.raise_for_status()
    r = requests.put(url, headers=headers, json=body, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()["commit"]["sha"]


def run_plane(plane: str, service: str, sha: str) -> subprocess.CompletedProcess[str]:
    """One plane check for the commit sha of service, as the nightly verification runs it."""
    script = ROOT / "scripts" / f"validate-golden-path-{plane}.sh"
    env = {**os.environ, "GOLDEN_PATH_SERVICE": service}
    return subprocess.run(
        ["bash", str(script), "--expect-sha", sha], capture_output=True, text=True, cwd=ROOT, env=env, check=False
    )


def wait_for(
    check: Callable[[], bool], timeout: float, interval: float, sleep: Callable[[float], None] = time.sleep
) -> bool:
    """True as soon as check() is; False once timeout seconds have passed without it."""
    deadline = time.monotonic() + timeout
    while True:
        if check():
            return True
        if time.monotonic() + interval > deadline:
            return False
        sleep(interval)


def health_in_staging(service: str, namespace: str = "staging") -> bool:
    """The service answers 2xx on /health through the API server's service proxy, as the planes reach it."""
    path = f"/api/v1/namespaces/{namespace}/services/{service}:http/proxy/health"
    return subprocess.run(["kubectl", "get", "--raw", path], capture_output=True, check=False).returncode == 0
