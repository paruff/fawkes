"""The health check says whether the database answers, and logs why when it does not."""

import logging

import pytest
from app import database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def use(monkeypatch: pytest.MonkeyPatch, url: str) -> None:
    monkeypatch.setattr(database, "SessionLocal", sessionmaker(bind=create_engine(url)))


def test_a_reachable_database_is_healthy(monkeypatch: pytest.MonkeyPatch) -> None:
    use(monkeypatch, "sqlite://")
    assert database.check_db_connection() is True


def test_an_unreachable_database_is_unhealthy_and_logged(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    use(monkeypatch, "sqlite:////nonexistent-dir/x.db")
    with caplog.at_level(logging.ERROR):
        assert database.check_db_connection() is False
    assert "unable to open database file" in caplog.text
