"""Retired manifests (#2312): DevLake and Jenkins must not be deployed or wired.

Both components are retired -- DevLake decommissioned 2026-09-16, Jenkins replaced
by Tekton per ADR-036 -- but the YAML wiring them survived. RETIRED.md is now the
only place in this repo that records their retirement; nothing under platform/
may name them again.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RETIRED = ("devlake", "jenkins")


def _platform_manifests():
    for suffix in ("*.yaml", "*.yml"):
        for path in sorted((ROOT / "platform").rglob(suffix)):
            # Skip dot-dirs (.terraform/) -- vendored third-party files.
            if any(part.startswith(".") for part in path.parts):
                continue
            yield path


def test_no_retired_component_references_in_platform_manifests() -> None:
    hits = [
        f"{path.relative_to(ROOT)}:{lineno}: {line.strip()}"
        for path in _platform_manifests()
        for lineno, line in enumerate(path.read_text().splitlines(), 1)
        if any(name in line.lower() for name in RETIRED)
    ]
    assert not hits, (
        "Retired-component references remain in platform/ manifests (they belong in RETIRED.md):\n" + "\n".join(hits)
    )
