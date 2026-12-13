"""check_database sends a statement SQLAlchemy 2 accepts."""

import asyncio
from contextlib import asynccontextmanager

from fawkes_common.health import HealthStatus, check_database
from sqlalchemy.sql.elements import TextClause


class Engine:
    """Refuses a raw string, as SQLAlchemy 2 does."""

    @asynccontextmanager
    async def connect(self):
        yield self

    async def execute(self, statement) -> None:
        if not isinstance(statement, TextClause):
            raise TypeError(f"Not an executable object: {statement!r}")


def test_a_database_that_answers_is_healthy() -> None:
    assert asyncio.run(check_database(Engine())).status is HealthStatus.HEALTHY
