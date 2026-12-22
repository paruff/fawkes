"""The nightly AKS run also reports the smoke files it doesn't gate on yet (#3485).

Three files gate the run. The other files that apply to AKS run after them, report pass and fail per file,
and never fail the job, so each can join the gate once it holds (the way the LAN smoke report works).
"""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "aks-smoke-tests.yml"
GATED = {"test_argocd.py", "test_platform_services.py", "test_platform_workloads.py"}
# test_smoke.py checks a kind cluster's nodes, not the platform, so it is not run on AKS.
NOT_FOR_AKS = {"test_smoke.py"}


def _steps() -> list[dict]:
    return yaml.safe_load(WORKFLOW.read_text())["jobs"]["smoke"]["steps"]


def _step(name: str) -> dict:
    return next(s for s in _steps() if s.get("name") == name)


def _files(run: str) -> set[str]:
    return {Path(word).name for word in run.split() if word.startswith("tests/smoke/test_")}


def test_the_gate_still_runs_its_three_files() -> None:
    assert _files(_step("Run the platform smoke tests")["run"]) == GATED


def test_every_other_aks_file_is_reported() -> None:
    every = {p.name for p in (ROOT / "tests" / "smoke").glob("test_*.py")}
    reported = _files(_step("Report the smoke files not yet gated")["run"])
    assert reported == every - GATED - NOT_FOR_AKS


def test_the_report_never_fails_the_job_and_runs_after_a_red_gate() -> None:
    step = _step("Report the smoke files not yet gated")
    assert step["if"] == "always()"
    assert step["continue-on-error"] is True
    assert "--junitxml=reports/aks-smoke-report-junit.xml" in step["run"]


def test_the_status_report_still_reads_only_the_gated_junit() -> None:
    assert "--junit reports/aks-smoke-junit.xml" in _step("Write the status report")["run"]


def test_the_report_results_are_uploaded() -> None:
    upload = next(s for s in _steps() if str(s.get("with", {}).get("name", "")).startswith("aks-smoke-report-"))
    assert upload["if"] == "always()"
    assert upload["with"]["path"] == "reports/aks-smoke-report-junit.xml"


def test_the_runner_installs_what_the_smoke_files_import() -> None:
    """Five of the reported files import yaml; without it they error before running (first branch run, #3485)."""
    assert "PyYAML==" in _step("Install pytest")["run"]
