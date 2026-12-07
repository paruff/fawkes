"""HTTP surface, alerting payload and rule-based root-cause analysis."""

from datetime import datetime, timezone

import pytest
from app import detector as detection_module
from app import main, rca
from fastapi.testclient import TestClient

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)

PACKAGING_BUG = (
    "app/main.py and app/detector.py use `from .models import detector`, but models/ is a sibling of app/ "
    "(Dockerfile: COPY app, COPY models), so this import fails inside the service: models never initialise, /ready is "
    "always 503 and the detection loop dies on start. Fix the import, then drop this marker."
)


def anomaly(metric: str = "error_rate", severity: str = "critical", confidence: float = 0.9) -> main.AnomalyScore:
    return main.AnomalyScore(
        metric=metric,
        timestamp=NOW,
        score=0.95,
        confidence=confidence,
        value=50.0,
        expected_value=2.0,
        severity=severity,
    )


def detection(id_: str, **kw) -> main.AnomalyDetection:
    alerted = kw.pop("alerted", False)
    return main.AnomalyDetection(id=id_, anomaly=anomaly(**kw), detected_at=NOW, alerted=alerted)


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(main, "recent_anomalies", [])
    return TestClient(main.app)


# --- anomalies API ----------------------------------------------------------------------------------------


def test_anomalies_are_listed_with_id_timestamp_and_severity(client: TestClient) -> None:
    main.recent_anomalies.extend([detection("a1"), detection("a2", severity="low")])
    body = client.get("/api/v1/anomalies").json()
    assert [a["id"] for a in body] == ["a1", "a2"]
    assert all(a["detected_at"] and a["anomaly"]["severity"] for a in body)


def test_filter_by_severity_metric_and_limit(client: TestClient) -> None:
    main.recent_anomalies.extend(
        [detection("a1"), detection("a2", severity="low"), detection("a3", metric="cpu"), detection("a4")]
    )
    critical = client.get("/api/v1/anomalies", params={"severity": "critical"}).json()
    assert {a["anomaly"]["severity"] for a in critical} == {"critical"} and len(critical) == 3
    assert [a["id"] for a in client.get("/api/v1/anomalies", params={"metric": "cpu"}).json()] == ["a3"]
    assert len(client.get("/api/v1/anomalies", params={"limit": 2}).json()) == 2


def test_single_anomaly_and_404(client: TestClient) -> None:
    main.recent_anomalies.append(detection("a1"))
    assert client.get("/api/v1/anomalies/a1").json()["id"] == "a1"
    assert client.get("/api/v1/anomalies/nope").status_code == 404


def test_stats_count_severity_rca_and_alerts(client: TestClient) -> None:
    done = detection("a1", alerted=True)
    done.root_cause = main.RootCause(
        anomaly_id="a1",
        likely_causes=[],
        correlated_metrics=[],
        recent_events=[],
        remediation_suggestions=[],
        runbook_links=[],
    )
    main.recent_anomalies.extend([done, detection("a2", severity="low")])
    stats = client.get("/stats").json()
    assert stats["total_anomalies"] == 2
    assert stats["severity_counts"] == {"critical": 1, "low": 1}
    assert (stats["with_root_cause_analysis"], stats["alerts_sent"]) == (1, 1)
    assert stats["false_positive_threshold"] == main.FALSE_POSITIVE_THRESHOLD == 0.05


def test_rca_trigger_unknown_existing_and_new(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    ran = []

    async def fake_rca(item, recent):
        ran.append(item.id)

    monkeypatch.setattr(rca, "perform_root_cause_analysis", fake_rca)
    assert client.post("/api/v1/anomalies/nope/rca").status_code == 404
    main.recent_anomalies.append(detection("a1"))
    assert client.post("/api/v1/anomalies/a1/rca").json() == {"message": "RCA triggered", "anomaly_id": "a1"}
    assert ran == ["a1"]  # background task ran after the response


def test_health_is_up_and_reports_llm_configuration(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "LLM_API_KEY", "")
    body = client.get("/health").json()
    assert body["status"] == "UP" and body["service"] == "anomaly-detection"
    assert body["prometheus_connected"] is False and body["llm_configured"] is False


@pytest.mark.xfail(strict=True, reason=PACKAGING_BUG)
def test_health_reports_models_loaded_once_initialised(client: TestClient) -> None:
    from models import detector

    detector.initialize_models()
    assert client.get("/health").json()["models_loaded"] is True


@pytest.mark.xfail(strict=True, reason=PACKAGING_BUG)
def test_models_endpoint_lists_the_algorithms(client: TestClient) -> None:
    body = client.get("/api/v1/models")
    assert body.status_code == 200 and len(body.json()["models"]) >= 4


def test_metrics_are_exposed_for_prometheus(client: TestClient) -> None:
    text = client.get("/metrics/").text
    assert "anomaly_detection_models_loaded" in text and "anomaly_detection_rca_total" in text


# --- alerting ---------------------------------------------------------------------------------------------


class Recorder:
    def __init__(self, status: int = 200) -> None:
        self.status: int = status
        self.posts: list[tuple[str, list]] = []

    async def post(self, url: str, json: list, timeout: float):
        self.posts.append((url, json))
        return type("R", (), {"status_code": self.status})()


async def test_alert_carries_the_anomaly_details_to_alertmanager() -> None:
    http = Recorder(status=202)
    await detection_module.send_alert(detection("a1"), http)
    url, (alert,) = http.posts[0]
    assert url.endswith("/api/v2/alerts")
    assert alert["labels"] == {
        "alertname": "AnomalyDetected",
        "severity": "critical",
        "metric": "error_rate",
        "anomaly_id": "a1",
    }
    assert (
        "Actual: 50.00" in alert["annotations"]["description"]
        and "Expected: 2.00" in alert["annotations"]["description"]
    )
    assert alert["startsAt"] == NOW.isoformat()


async def test_an_unreachable_alertmanager_is_raised_so_the_caller_does_not_mark_it_alerted() -> None:
    class Down:
        async def post(self, *a, **k):
            raise ConnectionError("alertmanager down")

    with pytest.raises(ConnectionError):
        await detection_module.send_alert(detection("a1"), Down())


async def test_a_rejected_alert_does_not_raise() -> None:
    await detection_module.send_alert(detection("a1"), Recorder(status=500))


# --- rule-based root cause analysis -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("metric", "cause", "runbook"),
    [
        ("http_error_rate", "error rate", "high-error-rate"),
        ("container_cpu_usage", "exhaustion", "resource-exhaustion"),
        ("http_request_latency", "Downstream", "high-latency"),
        ("tekton_pipelinerun_total", "Build configuration", "build-failures"),
    ],
)
def test_causes_and_runbooks_follow_the_kind_of_metric(metric: str, cause: str, runbook: str) -> None:
    causes, fixes = rca._generate_rule_based_suggestions(anomaly(metric), [], [])
    assert any(cause.lower() in c.lower() for c in causes)
    assert len(causes) == 3 and len(fixes) == 3
    assert any(runbook in link for link in rca._find_runbooks(anomaly(metric)))


def test_an_unrecognised_metric_falls_back_to_general_guidance() -> None:
    """The code comment promises three of each; today it yields one cause and one remediation (noted in plan.md)."""
    causes, fixes = rca._generate_rule_based_suggestions(anomaly("something_else"), [], [])
    assert causes == ["System configuration change or environmental factor"]
    assert fixes == ["Monitor system for pattern recurrence"]
    assert any("incident-response" in link for link in rca._find_runbooks(anomaly("something_else")))


def test_a_recent_deployment_is_put_first_among_the_causes() -> None:
    causes, _ = rca._generate_rule_based_suggestions(anomaly("cpu"), ["Deployment api v2 at 10:00"], [])
    assert causes[0] == "Recent deployment detected: Deployment api v2 at 10:00"


def test_correlated_metrics_are_named() -> None:
    causes, _ = rca._generate_rule_based_suggestions(anomaly("something_else"), [], ["cpu", "memory", "disk"])
    assert any("Correlated with anomalies in: cpu, memory" in c for c in causes)


def test_at_most_three_runbooks() -> None:
    assert len(rca._find_runbooks(anomaly("cpu_error_latency_build"))) == 3
