"""The AI observability dashboard queries only metrics and labels the services really emit (KL-19).

Replaces tests/bdd/features/ai-observability-dashboard.feature, whose steps mostly set a flag and asserted it.
"""

import json
import re
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DASHBOARD = ROOT / "platform/apps/grafana/dashboards/ai-observability.json"
SERVICES = ["anomaly-detection", "smart-alerting"]
# Labels Prometheus adds to every scraped series, not declared in code.
TARGET_LABELS = {"job", "instance", "namespace", "pod", "service_name"}
SUFFIXES = ("_bucket", "_sum", "_count")


@cache
def dashboard() -> dict:
    data = json.loads(DASHBOARD.read_text())
    return data.get("dashboard", data)


@cache
def emitted() -> dict[str, set[str]]:
    """Metric name -> label names, from the prometheus_client definitions in the services' code."""
    found: dict[str, set[str]] = {}
    pattern = r"(Counter|Gauge|Histogram)\(\s*\"(\w+)\",\s*\"[^\"]*\"(?:,\s*\[([^\]]*)\])?"
    for service in SERVICES:
        for path in (ROOT / "services" / service / "app").rglob("*.py"):
            for kind, name, labels in re.findall(pattern, path.read_text()):
                names = {name} | ({name + s for s in SUFFIXES} if kind == "Histogram" else set())
                for n in names:
                    found[n] = set(re.findall(r"\"(\w+)\"", labels or ""))
    return found


def queries() -> list[str]:
    d = dashboard()
    exprs = [t["expr"] for p in d["panels"] for t in p.get("targets", []) if t.get("expr")]
    exprs += [a["expr"] for a in d["annotations"]["list"] if a.get("expr")]
    return exprs + [v["query"] for v in d["templating"]["list"] if isinstance(v.get("query"), str)]


def label_uses() -> set[tuple[str, str]]:
    """(metric, label) for every label a query filters, groups or lists values by."""
    uses = set()
    for q in queries():
        for metric, selector in re.findall(r"(\w+)\{([^}]*)\}", q):
            uses |= {(metric, label) for label in re.findall(r"(\w+)\s*=~?", selector)}
        for labels, metric in re.findall(r"by \(([^)]*)\)\s*\((?:rate|increase)?\(?(\w+)", q):
            uses |= {(metric, label.strip()) for label in labels.split(",")}
        uses |= set(re.findall(r"label_values\((\w+),\s*(\w+)\)", q))
    return {(m, label) for m, label in uses if m.startswith(("anomaly_detection", "smart_alerting"))}


def test_dashboard_has_its_title_sections_and_refresh() -> None:
    rows = [p["title"] for p in dashboard()["panels"] if p["type"] == "row"]
    assert dashboard()["title"] == "AI Observability Dashboard"
    for section in ["Active Anomalies Feed", "Anomaly Detection Performance", "Smart Alert Groups"]:
        assert any(r.startswith(section) for r in rows), section
    assert {"Root Cause Analysis", "Historical Trends"} <= set(rows)
    assert dashboard()["refresh"] == "30s"


def test_severity_metric_and_source_filters_exist() -> None:
    assert {v["name"] for v in dashboard()["templating"]["list"]} >= {"severity", "metric", "alert_source"}


def test_critical_anomalies_are_annotated() -> None:
    exprs = [a.get("expr", "") for a in dashboard()["annotations"]["list"]]
    assert 'anomaly_detection_total{severity="critical"}' in exprs


def test_every_queried_metric_is_emitted_by_a_service() -> None:
    names = {m for q in queries() for m in re.findall(r"\b((?:anomaly_detection|smart_alerting)_\w+)", q)}
    assert names, "no AI metrics found in the dashboard"
    assert names <= emitted().keys()


@pytest.mark.parametrize(
    ("metric", "label"),
    [
        pytest.param(
            m,
            label,
            marks=pytest.mark.xfail(
                strict=True,
                reason="'Alert Groups by Service' groups smart_alerting_grouped_total by `service`, but the counter "
                "has no labels, so the pie can only show one unlabeled slice (#2841).",
            ),
        )
        if (m, label) == ("smart_alerting_grouped_total", "service")
        else (m, label)
        for m, label in sorted(label_uses())
    ],
)
def test_every_label_the_dashboard_uses_is_emitted(metric: str, label: str) -> None:
    assert label in emitted()[metric] | TARGET_LABELS


def test_timeline_calls_an_endpoint_the_service_has() -> None:
    html = (ROOT / "services/anomaly-detection/ui/timeline.html").read_text()
    paths = set(re.findall(r"\$\{API_BASE_URL\}(/[\w/]+)", html))
    routes = set(re.findall(r"@app\.get\(\"([^\"]+)\"", (ROOT / "services/anomaly-detection/app/main.py").read_text()))
    assert paths and paths <= routes


@pytest.mark.xfail(
    strict=True,
    reason="services/anomaly-detection/ui/timeline.html is not copied into the image or served by any route, so "
    "the standalone timeline interface does not exist at runtime (#2841).",
)
def test_timeline_ui_ships_in_the_image() -> None:
    assert "COPY ui" in (ROOT / "services/anomaly-detection/Dockerfile").read_text()
