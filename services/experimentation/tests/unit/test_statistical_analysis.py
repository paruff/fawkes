"""StatisticalAnalyzer: the z-test, per-variant stats and every branch of the recommendation text."""

import math

import pytest
from app.statistical_analysis import StatisticalAnalyzer

analyzer = StatisticalAnalyzer()
VARIANTS = [{"name": "control"}, {"name": "treatment"}]


def data(n: int, x: int, values: list[float] | None = None) -> dict:
    return {"sample_size": n, "conversions": x, "values": values or []}


def analyze(control: dict, treatment: dict, status: str = "running", alpha: float = 0.05):
    return analyzer.analyze_experiment(
        "exp-1", "Checkout", status, VARIANTS, {"control": control, "treatment": treatment}, alpha
    )


# --- two-proportion z-test ----------------------------------------------------------------------------------


def test_z_test_matches_the_hand_calculation() -> None:
    """10% vs 15% on 1000 each: pooled p=0.125, se=sqrt(.125*.875*.002), z=0.05/se, relative effect 0.5."""
    p, effect = analyzer._two_proportion_test(1000, 100, 1000, 150)
    z = 0.05 / math.sqrt(0.125 * 0.875 * 0.002)
    assert z == pytest.approx(3.3806, abs=1e-3)
    assert p == pytest.approx(0.000722, abs=2e-5)
    assert effect == pytest.approx(0.5)


def test_identical_groups_are_not_significant() -> None:
    p, effect = analyzer._two_proportion_test(500, 50, 500, 50)
    assert p == pytest.approx(1.0)
    assert effect == 0.0


@pytest.mark.parametrize(
    ("n1", "x1", "n2", "x2"), [(0, 0, 100, 10), (100, 10, 0, 0), (100, 0, 100, 0), (100, 100, 100, 100)]
)
def test_degenerate_inputs_return_no_evidence(n1: int, x1: int, n2: int, x2: int) -> None:
    """Empty group, or zero variance (all failures / all successes): p=1, effect 0, never a divide-by-zero."""
    assert analyzer._two_proportion_test(n1, x1, n2, x2) == (1.0, 0.0)


def test_effect_is_zero_when_control_converts_nobody() -> None:
    _, effect = analyzer._two_proportion_test(1000, 0, 1000, 40)
    assert effect == 0.0


def test_swapping_groups_keeps_p_value_and_flips_effect_sign() -> None:
    p_up, e_up = analyzer._two_proportion_test(1000, 100, 1000, 150)
    p_down, e_down = analyzer._two_proportion_test(1000, 150, 1000, 100)
    assert p_up == pytest.approx(p_down)
    assert e_up > 0 > e_down


# --- per-variant stats --------------------------------------------------------------------------------------


def test_variant_stats_with_values() -> None:
    s = analyzer._calculate_variant_stats("a", 4, 1, [1.0, 2.0, 3.0, 4.0])
    assert s.conversion_rate == 0.25
    assert s.mean_value == pytest.approx(2.5)
    assert s.std_dev == pytest.approx(1.2909944)  # sample std (ddof=1)
    low, high = s.confidence_interval
    assert low < 2.5 < high
    assert (low + high) / 2 == pytest.approx(2.5)


def test_variant_stats_single_value_has_a_degenerate_interval() -> None:
    s = analyzer._calculate_variant_stats("a", 1, 1, [7.0])
    assert (s.mean_value, s.std_dev, s.confidence_interval) == (7.0, 0.0, (7.0, 7.0))


def test_variant_stats_without_data_is_all_zero() -> None:
    s = analyzer._calculate_variant_stats("a", 0, 0, [])
    assert (s.conversion_rate, s.mean_value, s.std_dev, s.confidence_interval) == (0.0, 0.0, 0.0, (0.0, 0.0))


# --- analyze_experiment -------------------------------------------------------------------------------------


def test_clear_winner_is_named_and_recommended() -> None:
    result = analyze(data(1000, 100), data(1000, 150))
    assert result.winner == "treatment"
    assert result.statistical_significance is True
    assert result.control_variant == "control"
    assert result.effect_size == pytest.approx(0.5)
    assert result.confidence_level == pytest.approx(0.95)
    assert result.total_conversions == 250
    assert result.sample_size_per_variant == 1000
    assert "Winner: treatment" in result.recommendation and "50.0% improvement" in result.recommendation


def test_a_significantly_worse_variant_is_never_the_winner() -> None:
    result = analyze(data(1000, 150), data(1000, 100))
    assert result.statistical_significance is True
    assert result.winner is None
    assert "no clear winner" in result.recommendation


def test_missing_variant_data_is_treated_as_empty() -> None:
    result = analyzer.analyze_experiment("e", "n", "running", VARIANTS, {}, 0.05)
    assert result.p_value == 1.0
    assert result.winner is None
    assert "Need more data" in result.recommendation


def test_stricter_alpha_can_withhold_a_winner() -> None:
    assert analyze(data(1000, 100), data(1000, 150), alpha=0.0001).winner is None


# --- recommendation branches --------------------------------------------------------------------------------


@pytest.mark.parametrize("status", ["draft", "completed", "paused"])
def test_only_running_or_stopped_experiments_are_analysed(status: str) -> None:
    assert f"'{status}' state" in analyze(data(1000, 100), data(1000, 150), status=status).recommendation


def test_stopped_experiments_still_get_a_verdict() -> None:
    assert "Winner" in analyze(data(1000, 100), data(1000, 150), status="stopped").recommendation


def test_too_little_data_asks_to_continue_even_if_the_gap_is_large() -> None:
    rec = analyze(data(99, 10), data(500, 400)).recommendation
    assert "minimum 100 samples" in rec and "currently 99" in rec


def test_not_yet_significant_below_1000_keeps_running() -> None:
    assert "Continue running to reach target" in analyze(data(500, 50), data(500, 52)).recommendation


def test_not_significant_at_1000_suggests_keeping_control() -> None:
    assert "keeping control" in analyze(data(1000, 100), data(1000, 101)).recommendation


def test_winner_with_zero_control_conversions_skips_the_percentage() -> None:
    rec = analyze(data(1000, 0), data(1000, 60)).recommendation
    assert "Winner: treatment detected" in rec and "improvement" not in rec
