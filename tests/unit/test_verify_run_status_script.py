"""scripts/verify-run-status.sh reads a verification run and what it left behind, and changes nothing (#2353)."""

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/verify-run-status.sh"
SETTINGS = ROOT / ".claude/settings.json"


def test_the_script_exists_is_executable_and_strict() -> None:
    assert SCRIPT.is_file(), "scripts/verify-run-status.sh is missing"
    assert os.access(SCRIPT, os.X_OK)
    assert "set -euo pipefail" in SCRIPT.read_text()


def test_the_script_only_reads() -> None:
    text = SCRIPT.read_text()
    for verb in (
        r"\bapply\b",
        r"\bdestroy\b",
        r"\bdelete\b",
        r"lease (break|acquire)",
        r"gh workflow run",
        r"\brm\b",
        r"kubectl ",
    ):
        assert not re.search(verb, text), f"a read-only script must not contain {verb}"


def test_the_script_names_the_group_and_both_state_leases() -> None:
    text = SCRIPT.read_text()
    assert "fawkes-verify-rg" in text
    assert "verify-release-aks" in text and "verify-release-argocd" in text


def test_it_is_allowed_without_a_prompt() -> None:
    assert "Bash(scripts/verify-run-status.sh:*)" in SETTINGS.read_text()
