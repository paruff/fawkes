"""Unit tests must not inherit the hook's GIT_* variables.

A git hook runs with GIT_DIR (and sometimes GIT_INDEX_FILE) set. Tests that run `git ls-files` or
`git init` in a temp repo then read, and even rewrite, the hook's own index: a push from a worktree
failed 4 tests and left the worktree's index empty.
"""

import os


def test_git_environment_is_cleared_for_unit_tests() -> None:
    leaked = sorted(set(os.environ) & {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"})
    assert not leaked, f"hook git variables reach the tests: {leaked}"
