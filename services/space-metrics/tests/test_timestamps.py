"""Columns are timezone-naive; asyncpg refuses aware values, so they are converted."""

from datetime import datetime, timedelta, timezone

from app.models import Base

AWARE = datetime(2026, 1, 1, 12, 0, tzinfo=timezone(timedelta(hours=2)))


def test_every_timestamp_column_binds_aware_values_as_naive_utc():
    columns = [
        column for table in Base.metadata.tables.values() for column in table.columns if column.name == "timestamp"
    ]
    assert len(columns) >= 5
    for column in columns:
        convert = getattr(column.type, "process_bind_param", None)
        assert convert, f"{column} passes aware datetimes to the driver"
        assert convert(AWARE, None) == datetime(2026, 1, 1, 10, 0), column
        assert convert(datetime(2026, 1, 1, 10, 0), None) == datetime(2026, 1, 1, 10, 0), column
        assert convert(None, None) is None
