"""The DevEx dashboard and its alerts against the metrics space-metrics really emits (KL-19).

Replaces tests/bdd/features/devex-dashboard.feature, which had no step definitions and never ran.
"""

import json
import re
from functools import cache
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
ALERTS = ROOT / "platform/apps/space-metrics/devex-alerting-rules.yaml"
SERVICE_METRICS = ROOT / "services/space-metrics/app/metrics.py"


@cache
def dashboard() -> dict:
    data = json.loads((ROOT / "platform/apps/grafana/dashboards/devex-dashboard.json").read_text())
    return data.get("dashboard", data)


def queries() -> list[str]:
    d = dashboard()
    return [t["expr"] for p in d["panels"] for t in p.get("targets", []) if t.get("expr")] + [
        a["expr"] for a in d["annotations"]["list"] if a.get("expr")
    ]


@cache
def alert_rules() -> list[dict]:
    doc = yaml.safe_load(ALERTS.read_text())
    groups = (
        yaml.safe_load(doc["data"]["devex-alerts.yaml"])["groups"]
        if doc["kind"] == "ConfigMap"
        else doc["spec"]["groups"]
    )
    return [r for g in groups for r in g["rules"] if "alert" in r]


def emitted() -> set[str]:
    """space-metrics writes its exposition text by hand; every series it can emit has a `# TYPE` line."""
    return set(re.findall(r"# TYPE (\w+)", SERVICE_METRICS.read_text()))


def names(exprs: list[str]) -> set[str]:
    return set(re.findall(r"\b(space_[a-z_]+)", " ".join(exprs)))


def test_dashboard_has_its_sections_refresh_and_annotations() -> None:
    rows = [p["title"] for p in dashboard()["panels"] if p["type"] == "row"]
    for section in ["SATISFACTION", "PERFORMANCE", "ACTIVITY", "COMMUNICATION", "EFFICIENCY", "HISTORICAL TRENDS"]:
        assert any(section in r for r in rows), section
    assert dashboard()["refresh"] == "5m"
    assert dashboard()["templating"]["list"] == []
    assert {a["name"] for a in dashboard()["annotations"]["list"]} >= {"Deployments", "Incidents"}


def test_the_critical_alerts_are_defined() -> None:
    wanted = {"DevExHealthScoreLow", "NPSScoreLow", "HighFrictionIncidents", "HighCognitiveLoad", "HighBurnoutRate"}
    assert wanted <= {r["alert"] for r in alert_rules()}


def test_the_health_score_panel_metric_is_emitted() -> None:
    assert "space_devex_health_score" in names(queries()) & emitted()


@pytest.mark.xfail(
    strict=True,
    reason="Panels with no source in space-metrics (the five SPACE dimension scores, survey response rate, build "
    "success rate, code reviews, platform engagement, documentation contributions) and the Deployments and "
    "Incidents annotations still query metrics nothing emits (#2848).",
)
def test_every_dashboard_metric_is_emitted() -> None:
    assert names(queries()) <= emitted()


def test_no_dashboard_query_filters_on_team() -> None:
    """space-metrics stores no team, so a `team` filter would only ever match nothing (#2848)."""
    assert not [q for q in queries() if re.search(r"\bteam\s*[=!]", q)]


def test_the_configmap_copy_of_the_dashboard_matches_the_json() -> None:
    cm = yaml.safe_load((ROOT / "platform/apps/prometheus/devex-dashboard.yaml").read_text())
    assert json.loads(cm["data"]["devex-dashboard.json"]) == json.loads(
        (ROOT / "platform/apps/grafana/dashboards/devex-dashboard.json").read_text()
    )


def test_every_alert_metric_is_emitted() -> None:
    assert names([r["expr"] for r in alert_rules()]) <= emitted()


def test_percentage_alerts_use_the_services_0_to_100_scale() -> None:
    """space-metrics reports these as 0-100 (services/space-metrics/app/models.py), not 0-1 (#2848)."""
    percent = (
        "space_burnout_percentage",
        "space_change_failure_rate",
        "space_ai_adoption_rate",
        "space_valuable_work_percentage",
    )
    for rule in alert_rules():
        if rule["expr"].startswith(percent):
            assert float(rule["expr"].split()[-1]) > 1, rule["alert"]


def test_no_alert_text_refers_to_a_team_label() -> None:
    """space-metrics stores no team, so {{ $labels.team }} would always render empty (#2848)."""
    assert not [r["alert"] for r in alert_rules() if "$labels.team" in json.dumps(r)]


def test_alerts_are_a_prometheus_rule() -> None:
    """The Prometheus Operator loads only PrometheusRule objects, not a ConfigMap (#2848)."""
    assert yaml.safe_load(ALERTS.read_text())["kind"] == "PrometheusRule"


def test_the_space_metrics_app_deploys_the_alerts() -> None:
    """The space-metrics Argo CD Application syncs this kustomization, so listing the file deploys it (#2848)."""
    kustomization = yaml.safe_load((ALERTS.parent / "kustomization.yaml").read_text())
    assert ALERTS.name in kustomization["resources"]
