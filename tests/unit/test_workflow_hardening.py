"""Regression tests for CI workflow hardening (audit 2026-12-18)."""

import re
from pathlib import Path

import yaml

WORKFLOWS = Path(".github/workflows")


def _texts() -> dict[str, str]:
    return {p.name: p.read_text() for p in WORKFLOWS.glob("*.yml")}


def test_self_hosted_workflows_have_no_pull_request_trigger() -> None:
    offenders = [
        name
        for name, text in _texts().items()
        if re.search(r"^\s*runs-on:.*self-hosted", text, re.MULTILINE)
        and re.search(r"^\s*pull_request(_target)?:", text, re.MULTILINE)
    ]
    assert offenders == [], f"fork PRs would run on a self-hosted runner: {offenders}"


def test_kubeconfig_writes_are_private() -> None:
    offenders = [
        name
        for name, text in _texts().items()
        if re.search(r'>\s*"?\$HOME/\.kube/config"?', text) and "umask 077" not in text and "chmod 600" not in text
    ]
    assert offenders == [], f"kubeconfig written world-readable: {offenders}"


def test_terraform_apply_is_serialized() -> None:
    text = Path(".github/workflows/terraform-apply.yml").read_text()
    assert "concurrency:" in text, "a stale plan can apply after a newer merge"


def _run_scripts(text: str) -> list[str]:
    jobs = yaml.safe_load(text).get("jobs", {})
    return [step["run"] for job in jobs.values() for step in job.get("steps", []) if "run" in step]


def test_secrets_reach_scripts_through_env() -> None:
    """An expression in `run:` is pasted into the script, so a quote or `$` in the secret is shell code."""
    offenders = [
        name
        for name, text in _texts().items()
        if any(re.search(r"\$\{\{[^}]*\bsecrets\.", script) for script in _run_scripts(text))
    ]
    assert offenders == [], f"pass these through env: {offenders}"


def test_every_workflow_limits_its_token() -> None:
    offenders = []
    for name, text in _texts().items():
        workflow = yaml.safe_load(text)
        if "permissions" not in workflow and any("permissions" not in job for job in workflow["jobs"].values()):
            offenders.append(name)
    assert offenders == [], f"no permissions block: {offenders}"
