"""Detection algorithms and the Prometheus-driven detection step, on synthetic series."""

from datetime import datetime, timedelta, timezone

import pytest
from models import detector

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
FLAT = [10.0, 10.5, 9.5, 10.2, 9.8] * 6  # 30 steady samples


def stamps(n: int) -> list[datetime]:
    return [T0 + timedelta(minutes=i) for i in range(n)]


def with_spike(base: list[float], at: int, value: float) -> list[float]:
    return [*base[:at], value, *base[at + 1 :]]


class FakeResponse:
    def __init__(self, payload: dict, status: int = 200) -> None:
        self._payload, self.status_code = payload, status

    def json(self) -> dict:
        return self._payload


class FakeProm:
    """Records the query and returns a canned Prometheus range response."""

    def __init__(self, response: FakeResponse) -> None:
        self.response: FakeResponse = response
        self.calls: list[tuple[str, dict]] = []

    async def get(self, url: str, params: dict, timeout: float) -> FakeResponse:
        self.calls.append((url, params))
        return self.response


def matrix(values: list[float], metric: dict | None = None) -> FakeResponse:
    series: dict = {"metric": metric or {"__name__": "http_error_rate", "job": "api"}}
    series["values"] = [[(T0 + timedelta(minutes=i)).timestamp(), str(v)] for i, v in enumerate(values)]
    return FakeResponse({"status": "success", "data": {"result": [series]}})


@pytest.fixture(autouse=True)
def initialised(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(detector, "models_initialized", False)
    detector.initialize_models()


# --- models -----------------------------------------------------------------------------------------------


def test_initialize_models_loads_the_forest_and_flags_ready() -> None:
    assert detector.models_initialized is True
    assert detector.isolation_forest is not None


def test_at_least_four_algorithms_are_available_including_the_documented_ones() -> None:
    names = {m["name"] for m in detector.get_model_info()}
    assert len(names) >= 4
    assert {"Isolation Forest", "Statistical Z-Score", "IQR Method"} <= names


# --- statistical detectors --------------------------------------------------------------------------------


@pytest.mark.parametrize("fn", [detector._detect_zscore, detector._detect_iqr, detector._detect_rate_of_change])
def test_steady_series_raise_nothing(fn) -> None:
    assert fn(stamps(len(FLAT)), FLAT) == []


@pytest.mark.parametrize("fn", [detector._detect_zscore, detector._detect_iqr])
def test_constant_series_are_not_divided_by_zero(fn) -> None:
    assert fn(stamps(30), [5.0] * 30) == []


@pytest.mark.parametrize("fn", [detector._detect_zscore, detector._detect_iqr])
def test_too_few_samples_are_ignored(fn) -> None:
    assert fn(stamps(5), [1, 1, 1, 1, 100.0]) == []


@pytest.mark.parametrize(
    ("fn", "method"),
    [
        (detector._detect_zscore, "zscore"),
        (detector._detect_iqr, "iqr"),
        (detector._detect_rate_of_change, "rate_of_change"),
    ],
)
def test_a_spike_is_flagged_at_the_right_point_with_a_sane_score(fn, method: str) -> None:
    series = with_spike(FLAT, 20, 50.0)
    hits = fn(stamps(len(series)), series)
    assert hits, f"{method} missed a 5x spike"
    assert all(0.0 <= h[2] <= 1.0 and h[4] == method for h in hits)
    assert any(h[0] == stamps(len(series))[20] and h[1] == 50.0 for h in hits)


def test_zscore_expected_value_is_the_series_mean() -> None:
    series = with_spike(FLAT, 20, 50.0)
    (hit,) = detector._detect_zscore(stamps(len(series)), series)
    assert hit[3] == pytest.approx(sum(series) / len(series))


def test_iqr_flags_drops_as_well_as_spikes() -> None:
    series = with_spike(FLAT, 20, -40.0)
    assert any(h[1] == -40.0 for h in detector._detect_iqr(stamps(len(series)), series))


def test_rate_of_change_expected_value_is_the_previous_point() -> None:
    series = with_spike(FLAT, 20, 50.0)
    hit = next(h for h in detector._detect_rate_of_change(stamps(len(series)), series) if h[1] == 50.0)
    assert hit[3] == series[19]


def test_rate_of_change_needs_two_points() -> None:
    assert detector._detect_rate_of_change(stamps(1), [1.0]) == []


def test_isolation_forest_needs_twenty_points_and_finds_the_outlier() -> None:
    assert detector._detect_isolation_forest(stamps(10), [1.0] * 10) == []
    series = with_spike(FLAT, 20, 90.0)
    hits = detector._detect_isolation_forest(stamps(len(series)), series)
    assert any(h[1] == 90.0 for h in hits)
    assert all(h[2] >= detector.ANOMALY_THRESHOLD for h in hits)


# --- metric naming ----------------------------------------------------------------------------------------


def test_metric_name_includes_identifying_labels_only() -> None:
    labels = {"__name__": "cpu", "job": "api", "pod": "p-1", "noise": "x"}
    assert detector._format_metric_name(labels, "q") == "cpu{job=api,pod=p-1}"
    assert detector._format_metric_name({"__name__": "cpu"}, "q") == "cpu"
    assert detector._format_metric_name({}, "rate(x[5m])") == "rate(x[5m])"


# --- detect_anomalies (Prometheus in, scored anomaly out) -------------------------------------------------


async def test_error_rate_spike_is_detected_with_high_severity_and_confidence() -> None:
    prom = FakeProm(matrix(with_spike(FLAT, 29, 500.0)))
    (found,) = await detector.detect_anomalies("rate(errors[5m])", prom)
    assert found.metric == "http_error_rate{job=api}"
    assert found.value == 500.0
    assert found.severity in {"high", "critical"}
    assert found.confidence > 0.7  # several methods agree
    assert found.expected_value < found.value
    url, params = prom.calls[0]
    assert url.endswith("/api/v1/query_range") and params["query"] == "rate(errors[5m])" and params["step"] == "60s"


async def test_cpu_spike_names_the_metric_and_carries_an_expected_value() -> None:
    prom = FakeProm(
        matrix(with_spike([0.2, 0.25, 0.22, 0.21, 0.23] * 6, 29, 0.66), {"__name__": "container_cpu_usage"})
    )
    (found,) = await detector.detect_anomalies("cpu", prom)
    assert "cpu" in found.metric and found.expected_value == pytest.approx(0.23, abs=0.05)


@pytest.mark.xfail(
    strict=True,
    reason="Isolation Forest (contamination=0.05, min-max scaled scores) always flags its top outlier on any series of "
    "20+ points, so a steady metric is reported critical. Fix in the service, then drop this marker.",
)
async def test_a_quiet_metric_produces_no_anomaly() -> None:
    assert await detector.detect_anomalies("q", FakeProm(matrix(FLAT))) == []


@pytest.mark.parametrize(
    "response",
    [
        FakeResponse({}, status=500),
        FakeResponse({"status": "error"}),
        FakeResponse({"status": "success", "data": {"result": []}}),
        matrix([1.0] * 5),  # fewer than MIN_SAMPLES
    ],
    ids=["http-error", "prometheus-error", "no-series", "too-few-samples"],
)
async def test_unusable_prometheus_answers_yield_no_anomalies(response: FakeResponse) -> None:
    assert await detector.detect_anomalies("q", FakeProm(response)) == []


async def test_a_prometheus_failure_is_logged_not_raised() -> None:
    class Broken:
        async def get(self, *a, **k):
            raise ConnectionError("prometheus down")

    assert await detector.detect_anomalies("q", Broken()) == []


async def test_nothing_is_detected_before_models_are_initialised(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(detector, "models_initialized", False)
    assert await detector.detect_anomalies("q", FakeProm(matrix(with_spike(FLAT, 29, 500.0)))) == []


@pytest.mark.parametrize(
    ("score", "severity"),
    [(1.0, "critical"), (0.9, "critical"), (0.8, "high"), (0.75, "high"), (0.65, "medium"), (0.5, "low")],
)
async def test_severity_follows_the_score_bands(monkeypatch: pytest.MonkeyPatch, score: float, severity: str) -> None:
    only = lambda *_: [(T0, 1.0, score, 0.0, "zscore")]
    monkeypatch.setattr(detector, "_detect_zscore", only)
    monkeypatch.setattr(detector, "_detect_iqr", lambda *_: [])
    monkeypatch.setattr(detector, "_detect_rate_of_change", lambda *_: [])
    (found,) = await detector.detect_anomalies("q", FakeProm(matrix([1.0] * 12)))
    assert found.severity == severity


async def test_confidence_is_the_share_of_three_methods_that_agree(monkeypatch: pytest.MonkeyPatch) -> None:
    hit = lambda method: lambda *_: [(T0, 1.0, 0.8, 0.0, method)]
    monkeypatch.setattr(detector, "_detect_zscore", hit("zscore"))
    monkeypatch.setattr(detector, "_detect_iqr", hit("iqr"))
    monkeypatch.setattr(detector, "_detect_rate_of_change", lambda *_: [])
    (found,) = await detector.detect_anomalies("q", FakeProm(matrix([1.0] * 12)))
    assert found.confidence == pytest.approx(2 / 3)


async def test_a_quiet_metric_is_clean_for_the_statistical_methods() -> None:
    """What does hold today: with 20+ samples only the forest misfires; the three statistical methods stay quiet."""
    series = stamps(len(FLAT))
    assert detector._detect_zscore(series, FLAT) == []
    assert detector._detect_iqr(series, FLAT) == []
    assert detector._detect_rate_of_change(series, FLAT) == []
