"""Services removed from the repository stay removed: nothing still points at them (docs/ai-sdlc/legacy-service-removal).

nps, ai-code-review and anomaly-detection were never deployed and no release criterion needed them. A reference to
`services/<name>/` or to `<name>-ci` outside the history paths below is a dead link, and a catalog or workflow entry for a
service that no longer exists. Published images at ghcr.io/paruff/<name> stay, so the image path is not checked.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
# Services already removed. Each removal batch adds its name here in the same PR.
REMOVED = ["nps", "ai-code-review", "anomaly-detection"]
# History: plans, archive, the changelog, generated issue data and reports describe what was true when written.
HISTORY = (
    "docs/archive/",
    "docs/ai-sdlc/",
    "CHANGELOG.md",
    "data/issues/",
    "reports/",
    "tests/unit/test_removed_services.py",
    # CI runs `gitleaks detect --source .`, which scans all of git history, so an allowlist entry for a deleted file
    # stays for as long as that file's commits do (see ALLOWLISTED_FOR_HISTORY).
    ".gitleaks.toml",
)
# Deleted files whose history still holds a documentation example that gitleaks flags. Their allowlist entries must stay:
# removing them failed Security Scanning on the nps removal (commit 8d09c54, services/nps/DEPLOYMENT.md:22).
ALLOWLISTED_FOR_HISTORY = [r"services/nps/DEPLOYMENT\.md"]


def _tracked_text_files() -> list[tuple[str, str]]:
    names = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    found = []
    for name in names:
        path = ROOT / name
        if name.startswith(HISTORY) or not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        try:
            found.append((name, path.read_text()))
        except UnicodeDecodeError:
            continue
    return found


@pytest.mark.parametrize("service", REMOVED)
def test_the_service_and_its_pipeline_are_gone(service: str) -> None:
    assert not (ROOT / "services" / service).exists()
    assert not (ROOT / ".github" / "workflows" / f"{service}-ci.yml").exists()


@pytest.mark.parametrize("service", REMOVED)
def test_nothing_points_at_a_removed_service(service: str) -> None:
    name = re.escape(service)
    # `services/<name>` as a path, or `<name>-ci` as a workflow, not `ai-<name>` or `<name>-something-else`.
    pointer = re.compile(rf"(?<![\w-])(services/{name}(?![\w-])|{name}-ci(?![\w-]))")
    # The shared test workflow lists services that have their own pipeline; a removed one has none.
    own_pipeline_list = re.compile(rf"\|{name}\|")
    stale = []
    for file, text in _tracked_text_files():
        for number, line in enumerate(text.splitlines(), 1):
            if pointer.search(line) or (
                file == ".github/workflows/service-python-tests.yml" and own_pipeline_list.search(line)
            ):
                stale.append(f"{file}:{number}: {line.strip()[:110]}")
    assert not stale, "\n".join(stale)


@pytest.mark.parametrize("pattern", ALLOWLISTED_FOR_HISTORY)
def test_gitleaks_still_allowlists_deleted_files_that_history_flags(pattern: str) -> None:
    assert pattern in (ROOT / ".gitleaks.toml").read_text()
