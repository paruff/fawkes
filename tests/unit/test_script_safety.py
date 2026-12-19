"""Regression tests for validator script strict mode (audit 2026-12-18)."""

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]

# Leaf validators that must survive their own counters under `set -euo pipefail`:
# a post-increment `((VAR++))` on a zero-valued counter returns status 1 and
# errexit kills the script before it prints its summary (review C1).
LEAF_VALIDATORS = [
    "validate-at-e3-008.sh",
    "validate-at-e3-010.sh",
    "validate-at-e3-012.sh",
    "validate-issue-109.sh",
    "validate-security-plane.sh",
]

SUMMARY_MARKERS = {
    "validate-at-e3-008.sh": "Validation Summary",
    "validate-at-e3-010.sh": "Validation Summary",
    "validate-at-e3-012.sh": "Validation Summary",
    "validate-issue-109.sh": "Validation Summary",
    "validate-security-plane.sh": "Validation Summary",
}


def _run(script: Path, cwd: Path, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "KUBECONFIG": "/dev/null", **(extra_env or {})}
    return subprocess.run(
        ["bash", str(script)],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,  # the return code is the assertion; never raise here
    )


@pytest.mark.parametrize("name", LEAF_VALIDATORS)
def test_validator_reaches_its_summary(name: str) -> None:
    """A strict-mode validator must run to its summary, not die on the first check."""
    proc = _run(REPO / "scripts" / name, REPO)
    assert proc.returncode in (0, 1), (
        f"{name} crashed (rc={proc.returncode}):\n{proc.stdout[-2000:]}\n{proc.stderr[-500:]}"
    )
    assert SUMMARY_MARKERS[name] in proc.stdout, (
        f"{name} never reached its summary (rc={proc.returncode}):\n{proc.stdout[-2000:]}\n{proc.stderr[-500:]}"
    )


def test_epic3_final_survives_failing_children(tmp_path: Path) -> None:
    """validate-epic-3-final.sh must record a failing child, not die with it (review C1 parent variant)."""
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for child in (
        "validate-at-e3-008.sh",
        "validate-at-e3-010.sh",
        "validate-product-analytics.sh",
        "validate-at-e3-012.sh",
    ):
        stub = scripts / child
        stub.write_text("#!/usr/bin/env bash\nexit 1\n")
        stub.chmod(0o755)
    proc = _run(REPO / "scripts" / "validate-epic-3-final.sh", tmp_path)
    assert proc.returncode == 1, f"expected a FAILED verdict, got rc={proc.returncode}:\n{proc.stdout[-2000:]}"
    assert "Final Validation Summary" in proc.stdout, f"parent died before its summary:\n{proc.stdout[-2000:]}"
    assert proc.stdout.count("FAILED") >= 4, f"children were not all recorded:\n{proc.stdout[-2000:]}"


def test_run_unit_tests_survives_a_markerless_suite(tmp_path: Path) -> None:
    """run-unit-tests.sh must not die when a passing suite prints no marker line (review C2)."""
    runner = REPO / "scripts" / "run-unit-tests.sh"
    text = runner.read_text()
    suites = re.findall(r"^\s+(scripts/test-[\w.-]+\.sh)\s*$", text, re.MULTILINE)
    assert suites, "could not parse SUITES from run-unit-tests.sh"
    (tmp_path / "scripts").mkdir()
    shutil.copy(runner, tmp_path / "scripts" / "run-unit-tests.sh")
    for suite in suites:
        stub = tmp_path / suite
        stub.write_text("#!/usr/bin/env bash\necho 'suite finished'\n")
    proc = _run(tmp_path / "scripts" / "run-unit-tests.sh", tmp_path)
    assert proc.returncode == 0, (
        f"runner died on a markerless passing suite:\n{proc.stdout[-2000:]}\n{proc.stderr[-500:]}"
    )
    assert f"all {len(suites)} suites passed" in proc.stdout
