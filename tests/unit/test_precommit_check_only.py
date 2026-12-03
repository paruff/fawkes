"""Commit-stage hooks alert, they do not rewrite files; git-event hooks stay quiet (#2354).

A hook that edits files fails the commit, makes pre-commit stash and restore the working tree, and
leaves changes to re-stage. Two commits failed that way in the #2354 session, and every checkout
printed 36 hook lines because hooks without `stages` run on every git hook type.
"""

import stat
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())


def _hook(hook_id: str) -> dict:
    for repo in CONFIG["repos"]:
        for hook in repo["hooks"]:
            if hook["id"] == hook_id:
                return hook
    raise AssertionError(f"hook {hook_id} not found")


def test_unstaged_hooks_run_at_commit_only() -> None:
    assert CONFIG.get("default_stages") == ["pre-commit"]


def test_ruff_does_not_fix_in_place() -> None:
    assert "--fix" not in _hook("ruff").get("args", [])


def test_ruff_format_only_checks_and_shows_the_diff() -> None:
    args = _hook("ruff-format").get("args", [])
    assert "--check" in args and "--diff" in args


def test_shfmt_only_shows_the_diff() -> None:
    args = _hook("shfmt").get("args", [])
    assert "-d" in args and "-w" not in args


def test_fix_script_applies_the_fixers_on_demand() -> None:
    script = ROOT / "scripts/fix.sh"
    assert script.exists() and script.stat().st_mode & stat.S_IXUSR
    text = script.read_text()
    assert "ruff check --fix" in text and "ruff format" in text and "shfmt" in text
