"""Unit tests for suppression rules: which alert groups are held back, and why.

Rules are built so the outcome never depends on the wall clock (always-open or
long-closed windows, all-hours or no-hours lists). Redis is fakeredis.
"""

from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from app.suppression import SuppressionEngine
from fakeredis import FakeAsyncRedis, FakeServer

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


@pytest_asyncio.fixture
async def engine() -> AsyncIterator[SuppressionEngine]:
    client = FakeAsyncRedis(server=FakeServer(), decode_responses=True)
    yield SuppressionEngine(client)
    await client.aclose()


def alerts(name: str = "HighCPU", service: str = "api", severity: str = "medium", key: str = "k1") -> dict:
    return {"grouping_key": key, "alerts": [{"labels": {"alertname": name, "service": service, "severity": severity}}]}


# --- should_suppress: ordering, disabled rules, reasons -------------------------------------------------


async def test_no_rules_suppresses_nothing(engine: SuppressionEngine) -> None:
    assert await engine.should_suppress(alerts()) == (False, None)


async def test_the_reason_names_the_rule_type_and_rule(engine: SuppressionEngine) -> None:
    await engine.add_rule({"name": "Known cpu bug", "type": "known_issue", "alert_pattern": "High.*"})
    assert await engine.should_suppress(alerts()) == (True, "known_issue: Known cpu bug")


async def test_disabled_and_unknown_rules_are_ignored(engine: SuppressionEngine) -> None:
    await engine.add_rule({"name": "off", "type": "known_issue", "alert_pattern": ".*", "enabled": False})
    await engine.add_rule({"name": "odd", "type": "not-a-rule-type"})
    assert await engine.should_suppress(alerts()) == (False, None)


async def test_the_first_matching_rule_wins(engine: SuppressionEngine) -> None:
    await engine.add_rule({"name": "first", "type": "known_issue", "alert_pattern": "High.*"})
    await engine.add_rule(
        {"name": "second", "type": "time_based", "suppress_hours": list(range(24)), "suppress_severity": ["medium"]}
    )
    assert (await engine.should_suppress(alerts()))[1] == "known_issue: first"


# --- maintenance windows ---------------------------------------------------------------------------------


async def test_alert_inside_an_open_maintenance_window_is_suppressed(engine: SuppressionEngine) -> None:
    rule = {"name": "always", "type": "maintenance_window", "schedule": "* * * * *", "duration": 3600}
    assert await engine._check_maintenance_window(alerts(), rule) is True


async def test_alert_outside_the_window_is_not_suppressed(engine: SuppressionEngine) -> None:
    rule = {"name": "closed", "type": "maintenance_window", "schedule": "0 0 1 1 *", "duration": 60}
    assert await engine._check_maintenance_window(alerts(), rule) is False


async def test_window_only_covers_listed_services_and_severities(engine: SuppressionEngine) -> None:
    rule = {"schedule": "* * * * *", "duration": 3600, "services": ["db"], "suppress_severity": ["low"]}
    assert await engine._check_maintenance_window(alerts(service="api", severity="low"), rule) is False
    assert await engine._check_maintenance_window(alerts(service="db", severity="critical"), rule) is False
    assert await engine._check_maintenance_window(alerts(service="db", severity="low"), rule) is True


async def test_window_without_a_schedule_or_with_a_bad_one_suppresses_nothing(engine: SuppressionEngine) -> None:
    assert await engine._check_maintenance_window(alerts(), {"duration": 60}) is False
    assert await engine._check_maintenance_window(alerts(), {"schedule": "not a cron"}) is False


# --- known issues ------------------------------------------------------------------------------------------


async def test_known_issue_matches_by_pattern_and_service(engine: SuppressionEngine) -> None:
    rule = {"alert_pattern": "High.*", "services": ["api"]}
    assert await engine._check_known_issue(alerts("HighCPU", "api"), rule) is True
    assert await engine._check_known_issue(alerts("HighCPU", "db"), rule) is False
    assert await engine._check_known_issue(alerts("DiskFull", "api"), rule) is False
    assert await engine._check_known_issue(alerts("HighCPU", "db"), {"alert_pattern": "High.*"}) is True


async def test_expired_known_issue_stops_suppressing(engine: SuppressionEngine) -> None:
    assert (
        await engine._check_known_issue(alerts(), {"alert_pattern": ".*", "expires_at": "2020-01-01T00:00:00Z"})
        is False
    )
    assert (
        await engine._check_known_issue(alerts(), {"alert_pattern": ".*", "expires_at": "2999-01-01T00:00:00Z"}) is True
    )


async def test_known_issue_with_a_bad_pattern_or_date_does_not_raise(engine: SuppressionEngine) -> None:
    assert await engine._check_known_issue(alerts(), {"alert_pattern": "(unclosed"}) is False
    assert await engine._check_known_issue(alerts(), {"alert_pattern": ".*", "expires_at": "garbage"}) is True


# --- flapping ----------------------------------------------------------------------------------------------


async def test_alert_is_suppressed_once_it_fires_threshold_times(engine: SuppressionEngine) -> None:
    rule = {"threshold": 3, "window": 600}
    results = [await engine._check_flapping(alerts(), rule) for _ in range(4)]
    assert results == [False, False, True, True]


async def test_flapping_is_counted_per_grouping_key(engine: SuppressionEngine) -> None:
    rule = {"threshold": 2, "window": 600}
    assert await engine._check_flapping(alerts(key="a"), rule) is False
    assert await engine._check_flapping(alerts(key="b"), rule) is False
    assert await engine._check_flapping(alerts(key="a"), rule) is True


async def test_flapping_rule_with_a_pattern_only_suppresses_matching_alerts(engine: SuppressionEngine) -> None:
    rule = {"threshold": 1, "window": 600, "alert_pattern": "Disk.*"}
    assert await engine._check_flapping(alerts("HighCPU", key="x"), rule) is False
    assert await engine._check_flapping(alerts("DiskFull", key="y"), rule) is True


# --- cascades ----------------------------------------------------------------------------------------------


CASCADE = {"root_cause_alert": "NodeDown", "dependent_alerts": ["PodNotReady", "HighLatency"]}


async def test_dependents_are_suppressed_only_while_the_root_cause_is_active(engine: SuppressionEngine) -> None:
    assert await engine._check_cascade(alerts("PodNotReady"), CASCADE) is False
    assert await engine._check_cascade(alerts("NodeDown"), CASCADE) is False  # the root cause is never suppressed...
    assert await engine._check_cascade(alerts("PodNotReady"), CASCADE) is True  # ...but it makes its dependents quiet
    assert await engine._check_cascade(alerts("DiskFull"), CASCADE) is False  # unrelated alerts still page


async def test_incomplete_cascade_rule_suppresses_nothing(engine: SuppressionEngine) -> None:
    assert await engine._check_cascade(alerts("PodNotReady"), {"root_cause_alert": "NodeDown"}) is False
    assert await engine._check_cascade(alerts("PodNotReady"), {"dependent_alerts": ["PodNotReady"]}) is False


# --- time based --------------------------------------------------------------------------------------------


async def test_quiet_hours_suppress_only_listed_severities(engine: SuppressionEngine) -> None:
    always = {"suppress_hours": list(range(24)), "suppress_severity": ["low"]}
    assert await engine._check_time_based(alerts(severity="low"), always) is True
    assert await engine._check_time_based(alerts(severity="critical"), always) is False
    assert await engine._check_time_based(alerts(severity="low"), {**always, "suppress_hours": []}) is False


async def test_quiet_days_suppress_low_severity_by_default(engine: SuppressionEngine) -> None:
    every_day = {"suppress_days": [d.upper() for d in DAYS]}
    assert await engine._check_time_based(alerts(severity="info"), every_day) is True
    assert await engine._check_time_based(alerts(severity="critical"), every_day) is False
    assert await engine._check_time_based(alerts(severity="info"), {"suppress_days": []}) is False


# --- rule management and loading ---------------------------------------------------------------------------


async def test_add_update_and_delete_rules(engine: SuppressionEngine) -> None:
    await engine.add_rule({"id": "r1", "name": "one"})
    await engine.update_rule({"id": "r1", "name": "renamed"})
    await engine.update_rule({"id": "r2", "name": "new"})  # unknown id is added
    assert [r["name"] for r in engine.rules] == ["renamed", "new"]
    await engine.delete_rule("r1")
    assert [r["id"] for r in engine.rules] == ["r2"]


async def test_rules_load_from_yaml_and_a_broken_file_does_not_stop_the_rest(
    engine: SuppressionEngine, tmp_path
) -> None:
    (tmp_path / "good.yaml").write_text("name: Good\ntype: known_issue\nalert_pattern: '.*'\n")
    (tmp_path / "bad.yaml").write_text("- just\n- a list\n")  # loads, but is not a mapping: skipped
    await engine.load_rules_from_directory(str(tmp_path))
    assert [r["name"] for r in engine.rules] == ["Good"]
    assert engine.rules[0]["file_path"].endswith("good.yaml")


async def test_a_missing_rules_directory_is_created_with_disabled_examples(engine: SuppressionEngine, tmp_path) -> None:
    target = tmp_path / "rules"
    await engine.load_rules_from_directory(str(target))
    assert sorted(p.name for p in target.glob("*.yaml")) == ["example-1.yaml", "example-2.yaml"]
    assert engine.rules == []
    await engine.load_rules_from_directory(str(target))  # now they load, and are disabled
    assert len(engine.rules) == 2
    assert await engine.should_suppress(alerts()) == (False, None)


@pytest.mark.parametrize(
    ("rule", "group", "reason"),
    [
        ({"type": "maintenance_window", "schedule": "* * * * *"}, alerts(), "maintenance_window: r"),
        ({"type": "flapping", "threshold": 1, "window": 60}, alerts(), "flapping: r"),
        (
            {"type": "time_based", "suppress_hours": list(range(24)), "suppress_severity": ["medium"]},
            alerts(),
            "time_based: r",
        ),
        (
            {"type": "cascade", **CASCADE},
            alerts("PodNotReady"),
            "cascade: r",
        ),
    ],
    ids=["maintenance_window", "flapping", "time_based", "cascade"],
)
async def test_every_rule_type_reports_its_own_reason(
    engine: SuppressionEngine, rule: dict, group: dict, reason: str
) -> None:
    if rule["type"] == "cascade":
        await engine.redis.set("cascade:root_cause:NodeDown", "active")
    await engine.add_rule({"name": "r", **rule})
    assert await engine.should_suppress(group) == (True, reason)


async def test_api_rules_survive_a_restart_and_are_shared_between_replicas() -> None:
    """Both replicas read the same Redis hash, so a rule created on one applies to the other."""
    client = FakeAsyncRedis(server=FakeServer(), decode_responses=True)
    try:
        first = SuppressionEngine(client)
        await first.add_rule({"id": "rule-1", "name": "Silence checkout", "type": "known_issue", "alert_pattern": ".*"})

        second = SuppressionEngine(client)
        await second.load_rules_from_redis()

        assert [rule["id"] for rule in second.rules] == ["rule-1"]
        assert await second.should_suppress(alerts()) == (True, "known_issue: Silence checkout")
    finally:
        await client.aclose()
