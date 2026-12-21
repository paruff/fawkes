"""Checks for security.feature (AC-BETA-06), reusing the checks the platform already runs.

ExternalSecrets: the AKS smoke test that every ExternalSecret is synced (tests/smoke/test_platform_services.py).
Placeholders and image signatures: the Security plane (scripts/validate-golden-path-security.sh), read from the
JSON report it writes, so each step judges only its own check and not the plane's other ones.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXTERNAL_SECRETS_SMOKE = "tests/smoke/test_platform_services.py::test_every_external_secret_is_synced"


def external_secrets_synced() -> subprocess.CompletedProcess[str]:
    """The smoke test that fails while any ExternalSecret on the cluster is not Ready."""
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", EXTERNAL_SECRETS_SMOKE],
        capture_output=True,
        text=True,
        cwd=ROOT,
        check=False,
    )


def security_plane(service: str, workload_namespace: str) -> dict[str, dict]:
    """Run the Security plane for service's workload in workload_namespace; its checks by name, from its report."""
    reports = ROOT / "reports"
    before = set(reports.glob(f"golden-path-security-{service}-validation-*.json")) if reports.is_dir() else set()
    env = {**os.environ, "GOLDEN_PATH_SERVICE": service, "WORKLOAD_NAMESPACE": workload_namespace}
    script = ROOT / "scripts" / "validate-golden-path-security.sh"
    run = subprocess.run(["bash", str(script)], capture_output=True, text=True, cwd=ROOT, env=env, check=False)
    new = sorted(set(reports.glob(f"golden-path-security-{service}-validation-*.json")) - before)
    if not new:
        raise RuntimeError(f"the Security plane wrote no report:\n{(run.stdout + run.stderr)[-2000:]}")
    return checks(json.loads(new[-1].read_text()))


def checks(report: dict) -> dict[str, dict]:
    return {r["name"]: r for r in report.get("results", [])}


def passed(results: dict[str, dict], name: str) -> tuple[bool, str]:
    """Whether the plane's check called name passed, and its message; a check the plane didn't run fails."""
    if name not in results:
        return False, f"the Security plane did not run '{name}' (ran {sorted(results)})"
    return results[name]["status"] == "PASS", results[name].get("message", "")
