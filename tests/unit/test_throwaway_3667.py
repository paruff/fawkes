"""Throwaway: proves the merge gate goes red (#3667). Never merge."""

import os


def test_fails_in_ci() -> None:
    assert "GITHUB_ACTIONS" not in os.environ, "deliberate failure for #3667"
