"""Every Azure Terraform directory gets the same azurerm bump in one Dependabot PR.

#3093 bumped azurerm in infra/azure alone, and test_version_pins (ADR-040) went red
because the modules and examples stayed behind (fixed in #3318).
"""

import fnmatch
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def _azure_entry() -> dict:
    config = yaml.safe_load((ROOT / ".github/dependabot.yml").read_text())
    entries = [
        u
        for u in config["updates"]
        if u["package-ecosystem"] == "terraform" and "azure" in u.get("labels", [])
    ]
    assert len(entries) == 1, "one Dependabot entry should own every Azure Terraform directory"
    return entries[0]


def _azurerm_directories() -> set[str]:
    files = subprocess.run(
        ["git", "grep", "-l", "hashicorp/azurerm", "--", "infra/*.tf"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    return {"/" + str(Path(f).parent) for f in files}


def test_every_azurerm_directory_is_in_the_azure_entry() -> None:
    globs = _azure_entry().get("directories", [])
    missing = sorted(d for d in _azurerm_directories() if not any(fnmatch.fnmatch(d, g) for g in globs))
    assert not missing, f"Dependabot would leave these behind on an azurerm bump: {missing}"


def test_azurerm_bumps_come_as_one_pull_request() -> None:
    entry = _azure_entry()
    group = entry.get("groups", {}).get("azurerm", {})
    assert group.get("patterns") == ["hashicorp/azurerm"]
    assert group.get("group-by") == "dependency-name", "without it Dependabot opens one PR per directory"
