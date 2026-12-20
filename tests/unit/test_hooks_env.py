"""`make hooks-env` builds one environment the commit and push hooks run in.

Hooks need pytest and PyYAML (hooks-doctor, the artifact-chain and CI-parity checks) and the
pinned mkdocs plus mkdocs-material (the pre-push docs build). A fresh worktree has neither on
PATH, so a commit or push failed with `No module named 'yaml'` or `No module named 'material'`.
"""

import re
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "hooks-env.sh"


def _script() -> str:
    return SCRIPT.read_text()


def test_the_script_exists_and_is_executable() -> None:
    assert SCRIPT.is_file()
    assert SCRIPT.stat().st_mode & stat.S_IXUSR, "scripts/hooks-env.sh must be executable"
    assert _script().startswith("#!/usr/bin/env bash")
    assert "set -euo pipefail" in _script()


def test_it_installs_only_from_the_pinned_requirements_files() -> None:
    text = _script()
    assert "requirements-dev.txt" in text and "requirements.txt" in text
    # No ad hoc `pip install <name>`: every package comes from a file pinned with == (ADR-034).
    assert not re.search(r"pip install\s+(?!-r)(?!--)\w", text)


def test_the_mkdocs_pins_it_installs_exist_in_requirements() -> None:
    pins = {m for m in re.findall(r"^(mkdocs(?:-material)?)==", (ROOT / "requirements.txt").read_text(), re.MULTILINE)}
    assert pins == {"mkdocs", "mkdocs-material"}


def test_the_venv_is_shared_by_all_worktrees_and_ignored_by_git() -> None:
    # One venv in the main checkout, found through the git common dir, so a new worktree needs no rebuild.
    assert "--git-common-dir" in _script()
    assert ".venv-hooks" in (ROOT / ".gitignore").read_text().split()


def test_make_has_the_targets() -> None:
    makefile = (ROOT / "Makefile").read_text()
    assert re.search(r"^hooks-env:", makefile, re.MULTILINE)
    assert "hooks-env" in makefile.splitlines()[0], "list it in .PHONY"
    assert "scripts/hooks-env.sh" in makefile


def test_print_path_gives_a_line_a_shell_can_eval() -> None:
    import subprocess

    out = subprocess.run(["bash", str(SCRIPT), "--print-path"], capture_output=True, text=True, check=False)
    assert out.returncode == 0, out.stderr
    assert re.fullmatch(r'export PATH="[^"]+/\.venv-hooks/bin:\$PATH"\n?', out.stdout), out.stdout
