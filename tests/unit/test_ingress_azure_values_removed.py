"""The unused Azure Helm values for ingress-nginx are gone, and nothing points at them (#2854, AC6).

The Application in platform/apps/ingress-nginx/ serves every cluster with inline values; nothing deployed the Azure
values file or ran its validation script.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = ("values-azure.yaml", "validate-azure.sh")
REMOVED = ["platform/apps/ingress-nginx/values-azure.yaml", "platform/apps/ingress-nginx/validate-azure.sh"]
# History describes what was true when written.
HISTORY = ("docs/archive/", "docs/ai-sdlc/", "CHANGELOG.md", "tests/unit/test_ingress_azure_values_removed.py")


def _mentions() -> list[str]:
    names = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    found = []
    for name in names.splitlines():
        path = ROOT / name
        if name.startswith(HISTORY) or not path.is_file():
            continue
        try:
            text = path.read_text()
            if any(n in text for n in NAMES):
                found.append(name)
        except UnicodeDecodeError:
            continue
    return found


def test_the_azure_values_and_script_are_gone() -> None:
    assert [f for f in REMOVED if (ROOT / f).exists()] == []


def test_nothing_mentions_the_azure_values_or_script() -> None:
    assert _mentions() == []
