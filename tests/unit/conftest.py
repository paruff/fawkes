"""Unit-test fixtures shared by tests/unit."""

import pytest

# Set by git for hooks. Left in place they point `git` at the hook's repository instead of the one a test builds.
HOOK_GIT_VARIABLES = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")


@pytest.fixture(autouse=True)
def _without_hook_git_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in HOOK_GIT_VARIABLES:
        monkeypatch.delenv(name, raising=False)
