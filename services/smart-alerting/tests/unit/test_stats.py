"""/api/v1/stats and /api/v1/stats/reduction: the numbers an on-call lead reads to judge alert-fatigue reduction."""

import pytest
from app import main
from fastapi import HTTPException


class Counters:
    """Just the `get` the stats endpoints use."""

    def __init__(self, **values: str) -> None:
        self.values = {f"stats:{k}": v for k, v in values.items()}

    async def get(self, key: str) -> str | None:
        return self.values.get(key)


def use(monkeypatch: pytest.MonkeyPatch, **counters: str) -> None:
    monkeypatch.setattr(main, "redis_client", Counters(**counters))


async def test_stats_report_counts_and_fatigue_reduction(monkeypatch: pytest.MonkeyPatch) -> None:
    use(monkeypatch, total_received="10", total_suppressed="4", total_grouped="3", total_routed="5")
    assert await main.get_stats() == {
        "total_received": 10,
        "total_suppressed": 4,
        "total_grouped": 3,
        "total_routed": 5,
        "fatigue_reduction_percent": 40.0,
    }


async def test_stats_with_no_traffic_are_zero_not_a_division_error(monkeypatch: pytest.MonkeyPatch) -> None:
    use(monkeypatch)
    stats = await main.get_stats()
    assert stats["fatigue_reduction_percent"] == 0.0 and stats["total_received"] == 0


async def test_reduction_is_rounded_to_two_places(monkeypatch: pytest.MonkeyPatch) -> None:
    use(monkeypatch, total_received="3", total_suppressed="1")
    assert (await main.get_stats())["fatigue_reduction_percent"] == 33.33


@pytest.mark.parametrize(("suppressed", "met"), [("49", False), ("50", True), ("90", True)])
async def test_the_50_percent_target_is_inclusive(monkeypatch: pytest.MonkeyPatch, suppressed: str, met: bool) -> None:
    use(monkeypatch, total_received="100", total_suppressed=suppressed)
    result = await main.get_reduction_stats()
    assert result["target"] == 50.0 and result["target_met"] is met


async def test_stats_need_redis(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "redis_client", None)
    with pytest.raises(HTTPException) as error:
        await main.get_stats()
    assert error.value.status_code == 503
