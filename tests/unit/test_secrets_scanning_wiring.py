"""Secrets scanning is wired where the platform relies on it.

Replaces tests/bdd/features/secrets-scanning.feature. Detection behaviour itself
(planted tokens found, allowlists not hiding real values) is tested in
test_gitleaks_config.py; this file only checks the wiring around it.
"""

from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
SHARED_SCAN = "reusable-security-scanning.yml@"
SCANNER_HOOK_REPO = "gitleaks"


def _scanner_hooks() -> list[dict]:
    config = yaml.safe_load((REPO_ROOT / ".pre-commit-config.yaml").read_text())
    return [hook for repo in config["repos"] if SCANNER_HOOK_REPO in repo["repo"] for hook in repo["hooks"]]


def test_scanner_runs_on_every_commit() -> None:
    """A developer cannot commit a finding: the scanner hook runs at the commit stage."""
    commit_hooks = [h for h in _scanner_hooks() if "pre-push" not in h.get("stages", [])]
    assert commit_hooks, "no commit-stage scanner hook in .pre-commit-config.yaml"


def test_scanner_also_runs_on_push_over_the_pushed_commits() -> None:
    """A commit made with --no-verify is still caught before it reaches the remote."""
    push_hooks = [h for h in _scanner_hooks() if "pre-push" in h.get("stages", [])]
    assert push_hooks, "no pre-push scanner hook in .pre-commit-config.yaml"
    assert "origin/main..HEAD" in push_hooks[0]["entry"]


@pytest.mark.parametrize("workflow", ["code-quality.yml", "reusable-python-service-golden-path.yml"])
def test_ci_calls_the_shared_security_scan(workflow: str) -> None:
    """CI scans the full history through the shared uFawkesPipe workflow, not a local copy."""
    text = (REPO_ROOT / ".github" / "workflows" / workflow).read_text().lower()
    assert SHARED_SCAN in text


def test_developers_have_remediation_guidance() -> None:
    """The how-to a developer is pointed to after a finding exists."""
    assert (REPO_ROOT / "docs" / "how-to" / "security" / "secrets-management.md").is_file()
