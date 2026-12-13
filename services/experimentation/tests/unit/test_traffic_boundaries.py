"""A share of 0 admits nobody, whatever the user hashes to."""

from unittest.mock import MagicMock

import pytest
from app.experiment_manager import ExperimentManager


def manager_with(monkeypatch: pytest.MonkeyPatch, user_hash: float, traffic: float) -> ExperimentManager:
    experiment = MagicMock(status="running", traffic_allocation=traffic)
    experiment.variants = [{"name": "off", "allocation": 0.0}, {"name": "on", "allocation": 1.0}]
    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [experiment, None]
    db.refresh.side_effect = lambda row: None
    manager = ExperimentManager(db, MagicMock())
    monkeypatch.setattr(manager, "_hash_user", lambda key: user_hash)
    return manager


def test_zero_traffic_rejects_a_user_who_hashes_to_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    assert manager_with(monkeypatch, 0.0, 0.0).assign_variant("exp", "user", {}) is None


def test_a_zero_allocation_variant_is_never_chosen(monkeypatch: pytest.MonkeyPatch) -> None:
    assert manager_with(monkeypatch, 0.0, 1.0).assign_variant("exp", "user", {}).variant == "on"


def test_full_traffic_admits_the_highest_hash(monkeypatch: pytest.MonkeyPatch) -> None:
    assert manager_with(monkeypatch, 0.9999, 1.0).assign_variant("exp", "user", {}).variant == "on"
