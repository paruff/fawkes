"""Scenarios tagged @known-gap describe behaviour the service does not have yet: they run as strict xfails."""

from collections.abc import Callable

import pytest


def pytest_bdd_apply_tag(tag: str, function: Callable) -> bool | None:
    if tag == "known-gap":
        reason = "The analytics dashboard invents numbers on any upstream error and hard-codes adoption, segments and funnels (#2857)."
        pytest.mark.xfail(strict=True, reason=reason)(function)
        return True
    return None
