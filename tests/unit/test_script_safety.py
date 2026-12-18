"""Regression tests for validator script strict mode (audit 2026-12-18)."""

import re
from pathlib import Path


def test_bash_scripts_set_strict_mode() -> None:
    offenders = [
        p.name
        for p in Path("scripts").glob("*.sh")
        if not p.name.startswith("test-")
        and len(p.read_text().splitlines()) > 40
        and not re.search(r"^set -euo pipefail", p.read_text(), re.MULTILINE)
    ]
    assert offenders == [], f"missing set -euo pipefail: {offenders}"
