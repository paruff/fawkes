"""A scenario tagged @known-gap-<issue> describes behaviour the service does not have yet: it runs as a strict xfail."""

from collections.abc import Callable

import pytest


def pytest_bdd_apply_tag(tag: str, function: Callable) -> bool | None:
    if not tag.startswith("known-gap-"):
        return None
    issue = tag.removeprefix("known-gap-")
    pytest.mark.xfail(strict=True, reason=f"Known gap, see paruff/fawkes#{issue}")(function)
    return True
