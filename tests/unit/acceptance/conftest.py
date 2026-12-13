"""Kept product Gherkin (KL-19). A scenario tagged @known-gap-<issue> describes behaviour not there yet: strict xfail."""

from collections.abc import Callable

import pytest


def pytest_bdd_apply_tag(tag: str, function: Callable) -> bool | None:
    if not tag.startswith("known-gap-"):
        return None
    issue = tag.removeprefix("known-gap-")
    pytest.mark.xfail(strict=True, reason=f"Known gap, see paruff/fawkes#{issue}")(function)
    return True
