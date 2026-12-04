"""Pagination utilities for Fawkes services."""

from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class PageParams:
    """Pagination parameters from request."""

    page: int = 1
    page_size: int = 20
    max_page_size: int = 100

    def __post_init__(self):
        self.page = max(self.page, 1)
        self.page_size = max(self.page_size, 1)
        self.page_size = min(self.page_size, self.max_page_size)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


@dataclass
class PaginatedResponse(Generic[T]):
    """Paginated response wrapper."""

    items: list[T]
    total: int
    page: int
    page_size: int

    @property
    def total_pages(self) -> int:
        if self.page_size == 0:
            return 0
        return (self.total + self.page_size - 1) // self.page_size

    @property
    def has_next(self) -> bool:
        return self.page < self.total_pages

    @property
    def has_prev(self) -> bool:
        return self.page > 1


def paginate(items: list[T], params: PageParams, total: int | None = None) -> PaginatedResponse[T]:
    """Apply pagination to a list of items."""
    if total is None:
        total = len(items)
    start = params.offset
    end = start + params.limit
    return PaginatedResponse(
        items=items[start:end],
        total=total,
        page=params.page,
        page_size=params.page_size,
    )
