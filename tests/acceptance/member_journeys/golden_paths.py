"""Checks for golden_paths.feature (AC-BETA-02): each reference service runs, and its template still creates it.

The running checks reuse the GitOps plane (scripts/validate-golden-path-gitops.sh), which the nightly verification
already runs for staging, so the journey and the plane judge an environment the same way. The template check
compares the files the Backstage template's skeleton creates with the reference repository's files on GitHub.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
ENVIRONMENTS = {"staging": "staging", "production": "prod"}
TIMEOUT = 20


def gitops_plane(service: str, namespace: str) -> subprocess.CompletedProcess[str]:
    """The GitOps plane for service in namespace: its Application is Synced and Healthy and its pods are Ready."""
    script = ROOT / "scripts" / "validate-golden-path-gitops.sh"
    env = {**os.environ, "GOLDEN_PATH_SERVICE": service}
    return subprocess.run(
        ["bash", str(script), "--namespace", namespace],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env=env,
        check=False,
    )


def template_files(template: str, templates: Path = ROOT / "templates") -> set[str]:
    """The files the template's skeleton creates in the service repository, relative to its root."""
    skeleton = templates / template / "skeleton"
    if not skeleton.is_dir():
        raise FileNotFoundError(f"{skeleton} does not exist")
    return {p.relative_to(skeleton).as_posix() for p in skeleton.rglob("*") if p.is_file()}


def repo_files(repo: str, api: str = "https://api.github.com", token: str | None = None) -> set[str]:
    """The files on repo's default branch, from one recursive tree read."""
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = requests.get(f"{api.rstrip('/')}/repos/{repo}/git/trees/HEAD?recursive=1", headers=headers, timeout=TIMEOUT)
    r.raise_for_status()
    body = r.json()
    if body.get("truncated"):
        raise RuntimeError(f"{repo}'s tree is too large to read in one call, so its layout can't be compared")
    return {item["path"] for item in body["tree"] if item["type"] == "blob"}


def missing_from_reference(template: set[str], reference: set[str]) -> list[str]:
    """Files the template creates that the reference repository does not have."""
    return sorted(template - reference)
