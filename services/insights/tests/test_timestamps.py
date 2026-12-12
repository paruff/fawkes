"""Columns are TIMESTAMP without a time zone; PostgreSQL shifts an aware value by the session time zone."""

from datetime import datetime, timedelta, timezone

from app.models import Base
from sqlalchemy import DateTime

AWARE = datetime(2026, 1, 1, 12, 0, tzinfo=timezone(timedelta(hours=2)))


def test_every_datetime_column_binds_aware_values_as_naive_utc() -> None:
    columns = [
        column
        for table in Base.metadata.tables.values()
        for column in table.columns
        if isinstance(column.type, DateTime) or isinstance(getattr(column.type, "impl", None), DateTime)
    ]
    assert len(columns) >= 5
    for column in columns:
        convert = getattr(column.type, "process_bind_param", None)
        assert convert, f"{column} passes aware datetimes to the driver"
        assert convert(AWARE, None) == datetime(2026, 1, 1, 10, 0), column
        assert convert(None, None) is None
