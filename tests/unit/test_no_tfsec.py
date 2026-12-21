"""tfsec is retired upstream (merged into Trivy); Trivy's misconfig scan is the IaC check (#2385)."""

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
# Where the hook is defined and run: the hook config, the CI job, make targets.
TOOLING = (".pre-commit-config.yaml", ".github/workflows/pre-commit.yml", "Makefile")


@pytest.mark.parametrize("name", TOOLING)
def test_tfsec_is_not_installed_or_run(name: str) -> None:
    assert "tfsec" not in (REPO_ROOT / name).read_text().lower(), f"{name} still installs or runs tfsec"


def test_trivy_misconfig_scan_still_covers_terraform() -> None:
    workflow = (REPO_ROOT / ".github/workflows/security-and-terraform.yml").read_text()
    assert "--scanners vuln,misconfig" in workflow
