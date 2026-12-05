"""Property tests for fawkes_common.pagination (Hypothesis)."""

from fawkes_common.pagination import PageParams, PaginatedResponse, paginate
from hypothesis import given
from hypothesis import strategies as st

ints = st.integers(min_value=-1000, max_value=1000)
caps = st.integers(min_value=1, max_value=200)


@given(page=ints, page_size=ints, cap=caps)
def test_params_are_always_clamped(page, page_size, cap):
    """Whatever the client sends, page >= 1 and 1 <= page_size <= cap, so offset is never negative."""
    p = PageParams(page=page, page_size=page_size, max_page_size=cap)
    assert p.page >= 1
    assert 1 <= p.page_size <= cap
    assert p.offset >= 0
    assert p.limit == p.page_size


@given(items=st.lists(st.integers(), max_size=300), page_size=st.integers(1, 50))
def test_walking_every_page_returns_each_item_once_in_order(items, page_size):
    """Concatenating pages 1..total_pages reproduces the list: nothing lost, nothing duplicated."""
    first = paginate(items, PageParams(page=1, page_size=page_size))
    seen = []
    for n in range(1, first.total_pages + 1):
        seen += paginate(items, PageParams(page=n, page_size=page_size)).items
    assert seen == items


@given(total=st.integers(0, 500), page_size=st.integers(1, 100), page=st.integers(1, 100))
def test_has_next_matches_total_pages(total, page_size, page):
    """has_next is true exactly when a later page exists; has_prev exactly when page > 1."""
    r = PaginatedResponse(items=[], total=total, page=page, page_size=page_size)
    assert r.has_next == (page < r.total_pages)
    assert r.has_prev == (page > 1)


def test_zero_page_size_has_no_pages():
    """A zero page_size must not divide by zero."""
    assert PaginatedResponse(items=[], total=5, page=1, page_size=0).total_pages == 0
