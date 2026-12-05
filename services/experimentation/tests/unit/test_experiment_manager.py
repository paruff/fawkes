"""ExperimentManager against an in-memory SQLite database: lifecycle, sticky assignment, traffic and stats."""

from collections import Counter
from unittest.mock import MagicMock

import pytest
from app.database import Base
from app.experiment_manager import ExperimentManager
from app.models import ExperimentCreate, ExperimentUpdate
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


@pytest.fixture
def metrics() -> MagicMock:
    """A recording stand-in: the real collector registers global Prometheus counters, which breaks a second instance."""
    return MagicMock()


@pytest.fixture
def manager(metrics: MagicMock):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    yield ExperimentManager(session, metrics)
    session.close()


def create_payload(**overrides) -> ExperimentCreate:
    fields = {
        "name": "checkout-button",
        "description": "Bigger button",
        "hypothesis": "A bigger button converts better",
        "variants": [{"name": "control", "allocation": 0.5}, {"name": "treatment", "allocation": 0.5}],
        "metrics": ["conversion"],
        **overrides,
    }
    return ExperimentCreate(**fields)


def running(manager: ExperimentManager, **overrides) -> str:
    experiment = manager.create_experiment(create_payload(**overrides))
    manager.start_experiment(experiment.id)
    return experiment.id


# --- creation and lifecycle ---------------------------------------------------------------------------------


def test_create_starts_as_a_draft_and_counts_it(manager: ExperimentManager, metrics: MagicMock) -> None:
    created = manager.create_experiment(create_payload())
    assert created.status == "draft" and created.started_at is None
    assert [v.name for v in created.variants] == ["control", "treatment"]
    metrics.increment_experiments_total.assert_called_once_with(status="draft")


def test_allocations_must_sum_to_one(manager: ExperimentManager) -> None:
    bad = create_payload(variants=[{"name": "a", "allocation": 0.5}, {"name": "b", "allocation": 0.4}])
    with pytest.raises(ValueError, match="sum to 1.0"):
        manager.create_experiment(bad)
    assert manager.list_experiments().total == 0


def test_start_then_stop_records_timestamps_and_metrics(manager: ExperimentManager, metrics: MagicMock) -> None:
    exp_id = running(manager)
    started = manager.get_experiment(exp_id)
    assert started.status == "running" and started.started_at is not None
    stopped = manager.stop_experiment(exp_id)
    assert stopped.status == "stopped" and stopped.stopped_at is not None
    assert [c.kwargs["status"] for c in metrics.increment_experiments_total.call_args_list] == [
        "draft",
        "running",
        "stopped",
    ]


def test_start_and_stop_only_apply_from_the_right_state(manager: ExperimentManager) -> None:
    draft = manager.create_experiment(create_payload())
    assert manager.stop_experiment(draft.id).status == "draft"  # cannot stop what never ran
    manager.start_experiment(draft.id)
    first_start = manager.get_experiment(draft.id).started_at
    assert manager.start_experiment(draft.id).started_at == first_start  # restart is a no-op
    manager.stop_experiment(draft.id)
    assert manager.start_experiment(draft.id).status == "stopped"  # a stopped experiment cannot be revived


@pytest.mark.parametrize("operation", ["get_experiment", "start_experiment", "stop_experiment", "get_experiment_stats"])
def test_unknown_experiment_returns_none(manager: ExperimentManager, operation: str) -> None:
    assert getattr(manager, operation)("missing") is None


def test_unknown_experiment_cannot_be_updated_or_deleted(manager: ExperimentManager) -> None:
    assert manager.update_experiment("missing", ExperimentUpdate(description="x")) is None
    assert manager.delete_experiment("missing") is False


def test_delete_removes_the_experiment(manager: ExperimentManager) -> None:
    exp_id = manager.create_experiment(create_payload()).id
    assert manager.delete_experiment(exp_id) is True
    assert manager.get_experiment(exp_id) is None


def test_list_filters_by_status_and_paginates(manager: ExperimentManager) -> None:
    for i in range(3):
        manager.create_experiment(create_payload(name=f"exp-{i}"))
    running(manager, name="live")
    assert manager.list_experiments().total == 4
    live = manager.list_experiments(status="running")
    assert live.total == 1 and live.experiments[0].name == "live"
    page = manager.list_experiments(skip=1, limit=2)
    assert page.total == 4 and len(page.experiments) == 2 and (page.skip, page.limit) == (1, 2)


def test_draft_accepts_full_updates(manager: ExperimentManager) -> None:
    exp_id = manager.create_experiment(create_payload()).id
    updated = manager.update_experiment(
        exp_id, ExperimentUpdate(description="new", traffic_allocation=0.2, target_sample_size=5000)
    )
    assert (updated.description, updated.traffic_allocation, updated.target_sample_size) == ("new", 0.2, 5000)


def test_running_experiment_only_allows_traffic_changes(manager: ExperimentManager) -> None:
    """Changing the description or sample target mid-flight would muddy the result; traffic can be dialled down."""
    exp_id = running(manager)
    updated = manager.update_experiment(
        exp_id, ExperimentUpdate(description="new", traffic_allocation=0.1, target_sample_size=5000)
    )
    assert updated.traffic_allocation == 0.1
    assert updated.description == "Bigger button" and updated.target_sample_size == 1000


# --- assignment ---------------------------------------------------------------------------------------------


def test_only_running_experiments_assign(manager: ExperimentManager) -> None:
    draft = manager.create_experiment(create_payload())
    assert manager.assign_variant(draft.id, "u1", {}) is None
    assert manager.assign_variant("missing", "u1", {}) is None


def test_assignment_is_sticky_and_recorded_once(manager: ExperimentManager, metrics: MagicMock) -> None:
    exp_id = running(manager)
    first = manager.assign_variant(exp_id, "u1", {"plan": "pro"})
    again = manager.assign_variant(exp_id, "u1", {"plan": "free"})
    assert again.variant == first.variant
    metrics.increment_variant_assignments.assert_called_once_with(exp_id, first.variant)


def test_split_follows_the_allocation_weights(manager: ExperimentManager) -> None:
    exp_id = running(
        manager, variants=[{"name": "control", "allocation": 0.8}, {"name": "treatment", "allocation": 0.2}]
    )
    counts = Counter(manager.assign_variant(exp_id, f"user-{i}", {}).variant for i in range(2000))
    assert counts["control"] / 2000 == pytest.approx(0.8, abs=0.05)
    assert counts["treatment"] / 2000 == pytest.approx(0.2, abs=0.05)


def test_traffic_allocation_limits_who_enters(manager: ExperimentManager) -> None:
    exp_id = running(manager, traffic_allocation=0.25)
    entered = [u for u in range(2000) if manager.assign_variant(exp_id, f"user-{u}", {})]
    assert len(entered) / 2000 == pytest.approx(0.25, abs=0.05)


def test_zero_traffic_assigns_nobody_but_existing_users_keep_their_variant(manager: ExperimentManager) -> None:
    exp_id = running(manager)
    keeper = manager.assign_variant(exp_id, "early-user", {})
    manager.update_experiment(exp_id, ExperimentUpdate(traffic_allocation=0.0))
    assert manager.assign_variant(exp_id, "early-user", {}).variant == keeper.variant
    assert all(manager.assign_variant(exp_id, f"new-{i}", {}) is None for i in range(200))


def test_hash_is_deterministic_and_in_unit_interval(manager: ExperimentManager) -> None:
    values = [manager._hash_user(f"k{i}") for i in range(500)]
    assert all(0.0 <= v < 1.0 for v in values)
    assert manager._hash_user("same") == manager._hash_user("same")


def test_select_variant_falls_back_to_the_last_when_weights_fall_short(manager: ExperimentManager) -> None:
    """Allocations that sum a little under 1 (float rounding) must still assign somebody."""
    variants = [{"name": "a", "allocation": 0.0}, {"name": "b", "allocation": 0.0}]
    assert manager._select_variant("e", "u", variants) == "b"


# --- events and stats ---------------------------------------------------------------------------------------


def test_event_requires_an_assignment(manager: ExperimentManager, metrics: MagicMock) -> None:
    exp_id = running(manager)
    assert manager.track_event(exp_id, "nobody", "conversion") is False
    metrics.increment_event_total.assert_not_called()


def test_event_is_recorded_against_the_assigned_variant(manager: ExperimentManager, metrics: MagicMock) -> None:
    exp_id = running(manager)
    variant = manager.assign_variant(exp_id, "u1", {}).variant
    assert manager.track_event(exp_id, "u1", "conversion", value=9.5) is True
    metrics.increment_event_total.assert_called_once_with(exp_id, variant, "conversion")
    metrics.observe_event_value.assert_called_once_with(exp_id, variant, "conversion", 9.5)


def test_stats_count_assignments_and_distinct_converters_for_tracked_metrics_only(manager: ExperimentManager) -> None:
    exp_id = running(manager)
    users = {}
    for i in range(400):
        users[f"u{i}"] = manager.assign_variant(exp_id, f"u{i}", {}).variant
    first = next(u for u, v in users.items() if v == "control")
    manager.track_event(exp_id, first, "conversion", 10.0)
    manager.track_event(exp_id, first, "conversion", 20.0)  # same user twice: one conversion, two values
    manager.track_event(exp_id, first, "page_view")  # not a tracked metric
    stats = manager.get_experiment_stats(exp_id)
    control = next(v for v in stats.variants if v.variant == "control")
    assert control.sample_size == sum(1 for v in users.values() if v == "control")
    assert control.conversions == 1
    assert control.mean_value == pytest.approx(15.0)
    assert stats.total_conversions == 1
    assert stats.status == "running"
