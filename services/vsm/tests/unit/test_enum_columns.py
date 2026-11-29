"""The migrations create enums with the lowercase values; the model must use the same."""

from app.models import Base
from sqlalchemy import Enum


def test_enum_columns_store_the_values_the_migrations_created():
    columns = [c for t in Base.metadata.tables.values() for c in t.columns if isinstance(c.type, Enum)]
    assert len(columns) >= 3
    for column in columns:
        assert column.type.enums == [member.value for member in column.type.enum_class], str(column)
