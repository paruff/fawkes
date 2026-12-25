"""The nightly AKS run also reports the smoke files it doesn't gate on yet (#3485).

Three files gate the run. The other files that apply to AKS run after them, report pass and fail per file,
and never fail the job, so each can join the gate once it holds (the way the LAN smoke report works).
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "aks-smoke-tests.yml"
GATED = {"test_argocd.py", "test_platform_services.py", "test_platform_workloads.py"}
# Each smoke file that never runs on AKS, with the reason.
NOT_FOR_AKS = {
    "test_smoke.py": "needs write access (it creates and deletes a pod) and checks a local cluster, not the platform",
}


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
    assert reported == every - GATED - NOT_FOR_AKS.keys()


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


def test_a_file_that_creates_pods_is_excluded_for_needing_write_access() -> None:
    """The verifier account is read-only, so the reason must say more than "it's for a local cluster"."""
    writers = {p.name for p in (ROOT / "tests" / "smoke").glob("test_*.py") if '"run",\n' in p.read_text()}
    assert writers == {"test_smoke.py"}
    for name in writers:
        assert "write access" in NOT_FOR_AKS[name]


def _smoke_module(name: str, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    monkeypatch.syspath_prepend(str(ROOT / "tests" / "smoke"))
    spec = importlib.util.spec_from_file_location(f"skip_reason_{name}", ROOT / "tests" / "smoke" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module


def _fake_commands(monkeypatch: pytest.MonkeyPatch, answers: dict[str, tuple[int, str, str]]) -> None:
    """Answer each command by the first key found in it: (exit code, stdout, stderr)."""

    def run(cmd: list[str], check: bool = False, **_: object) -> subprocess.CompletedProcess:
        code, out, err = next(answer for key, answer in answers.items() if key in " ".join(cmd))
        if check and code:
            raise subprocess.CalledProcessError(code, cmd, out, err)
        return subprocess.CompletedProcess(cmd, code, out, err)

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(subprocess, "check_output", lambda cmd, **_: run(cmd, check=True).stdout)


def _nodes(provider: str) -> tuple[int, str, str]:
    return 0, json.dumps({"items": [{"spec": {"providerID": provider}}]}), ""


@pytest.mark.parametrize(
    ("provider", "reason"), [("azure:///subscriptions/x", "no Azure CLI login"), ("k3s://node", "not an AKS cluster")]
)
def test_the_aks_file_skips_for_the_true_reason(provider: str, reason: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """In CI the context isn't named *-aks, so the file said "not AKS" on AKS; what is missing is an Azure login."""
    module = _smoke_module("test_aks", monkeypatch)
    _fake_commands(
        monkeypatch,
        {
            "current-context": (0, "golden-path-verifier\n", ""),
            "get nodes": _nodes(provider),
            "az account": (1, "", ""),
        },
    )
    with pytest.raises(pytest.skip.Exception, match=reason):
        module.test_uses_a_managed_identity_not_a_service_principal()


@pytest.mark.parametrize(
    ("stderr", "reason"),
    [
        ("Error from server (Forbidden): secrets is forbidden", "may not read"),
        ("Error from server (NotFound): secrets not found", "not created"),
    ],
)
def test_the_webhook_check_skips_for_the_true_reason(stderr: str, reason: str, monkeypatch: pytest.MonkeyPatch) -> None:
    module = _smoke_module("test_prometheus_stack", monkeypatch)
    _fake_commands(monkeypatch, {"get secret": (1, "", stderr)})
    with pytest.raises(pytest.skip.Exception, match=reason):
        module.test_alertmanager_can_read_the_chat_webhook_file()


def test_the_webhook_check_fails_on_any_other_error(monkeypatch: pytest.MonkeyPatch) -> None:
    module = _smoke_module("test_prometheus_stack", monkeypatch)
    _fake_commands(monkeypatch, {"get secret": (1, "", "Unable to connect to the server")})
    with pytest.raises(AssertionError, match="Unable to connect"):
        module.test_alertmanager_can_read_the_chat_webhook_file()
