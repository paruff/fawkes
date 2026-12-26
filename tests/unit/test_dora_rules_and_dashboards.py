"""Keep DORA recording rules, deployed dashboards and Grafana datasources in sync.

Known gaps are listed as constants and asserted for EXACT equality: a new drift
fails the test, and so does fixing a gap without deleting its entry.
"""

import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
REFERENCE_RULES = "platform/apps/prometheus/rules/dora.yml"
PROM_APP = "platform/apps/prometheus/prometheus-application.yaml"
DASHBOARDS_DIR = "platform/apps/grafana-dashboards"

# All empty since #2310. Add an entry only with an issue that will remove it.
KNOWN_MISSING_FROM_LIVE: set[str] = set()
KNOWN_ALERTS_MISSING_FROM_LIVE: set[str] = set()
KNOWN_UNPRODUCED_SERIES: set[str] = set()
KNOWN_UNPROVISIONED_UIDS: set[str] = set()

# These rule names also exist in uFawkesObs, sometimes with another unit, so a panel states ours (#2310).
SHARED_RULE_UNITS = {
    "dora:deployment_frequency:rate30d": "(per day)",
    "dora:lead_time_hours:p50_30d": "(hours)",
    "dora:change_failure_rate:ratio30d": "(%)",
    "dora:rework_rate:ratio": "(extra syncs per app)",
}

# Series fawkes does not produce itself; every entry is used by a live or reference rule.
EXTERNAL_SERIES = {
    "argocd_app_sync_total",  # Argo CD controller metrics
    "argocd_app_info",  # Argo CD controller metrics
    "tekton_pipelines_controller_pipelinerun_duration_seconds_bucket",  # Tekton controller
    "ALERTS_FOR_STATE",  # Prometheus itself, from the ArgoCDAppDegraded alert
    # The nightly canary run reports its own sync and run duration so the rules can subtract them (#3057).
    "fawkes_canary_argocd_syncs_total",
    "fawkes_canary_pipelinerun_duration_seconds_bucket",
    "fawkes_repo_deployment_frequency_per_day",  # services/dora-metrics/app/main.py
    "fawkes_repo_lead_time_hours",  # services/dora-metrics/app/main.py
    "nginx_ingress_controller_requests",  # ingress-nginx controller, for availability (#3031)
}

# The chart provisions these implicitly (kube-prometheus-stack sidecar); not verifiable from manifests.
IMPLICIT_DATASOURCE_UIDS = {"prometheus", "alertmanager"}

PROMQL_WORDS = {
    "sum", "avg", "min", "max", "count", "rate", "increase", "irate", "histogram_quantile",
    "last_over_time", "avg_over_time", "max_over_time", "min_over_time", "sum_over_time",
    "count_over_time", "stddev_over_time", "absent", "absent_over_time", "vector", "scalar",
    "time", "clamp_min", "clamp_max", "label_replace", "label_join", "by", "without", "on",
    "ignoring", "group_left", "group_right", "or", "and", "unless", "bool", "offset", "topk",
    "bottomk", "abs", "ceil", "floor", "round", "changes", "delta", "deriv", "resets", "sort",
    "sort_desc",
}  # fmt: skip


def _rules(root: Path, ref: bool) -> list[dict[str, Any]]:
    if ref:
        groups = yaml.safe_load((root / REFERENCE_RULES).read_text())["groups"]
        return [r for g in groups for r in g["rules"]]
    app = yaml.safe_load((root / PROM_APP).read_text())
    values = yaml.safe_load(app["spec"]["source"]["helm"]["values"])  # values is a YAML string
    rule_map = _find_key(values, "additionalPrometheusRulesMap")
    return [r for m in rule_map.values() for g in m["groups"] for r in g["rules"]]


def _find_key(obj: Any, key: str) -> Any:
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            if (found := _find_key(v, key)) is not None:
                return found
    return None


def reference_records(root: Path) -> tuple[set[str], set[str]]:
    rules = _rules(root, True)
    return {r["record"] for r in rules if "record" in r}, {r["alert"] for r in rules if "alert" in r}


def live_records(root: Path) -> tuple[set[str], set[str]]:
    # The live map holds only DORA groups (dora-alerts, dora-metrics), so no filtering.
    rules = _rules(root, False)
    return {r["record"] for r in rules if "record" in r}, {r["alert"] for r in rules if "alert" in r}


def live_rule_inputs(root: Path) -> set[str]:
    return {s for r in _rules(root, False) for s in series_in_expr(r["expr"])}


def _panels(panels: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    for p in panels:
        yield p
        yield from _panels(p.get("panels", []))


def _dashboards(root: Path) -> Iterator[tuple[str, dict[str, Any]]]:
    kust = yaml.safe_load((root / DASHBOARDS_DIR / "kustomization.yaml").read_text())
    for name in kust["resources"]:
        resource = yaml.safe_load((root / DASHBOARDS_DIR / name).read_text())
        if resource.get("kind") == "PrometheusRule":  # the folder also deploys an alert rule (#3722)
            continue
        for blob in resource["data"].values():
            yield name, json.loads(blob)


def dashboard_expressions(root: Path) -> Iterator[tuple[str, str, str, str]]:
    for name, dash in _dashboards(root):
        for panel in _panels(dash.get("panels", [])):
            for target in panel.get("targets", []):
                if target.get("expr"):
                    yield name, dash.get("title", ""), panel.get("title", ""), target["expr"]


def series_in_expr(expr: str) -> set[str]:
    # shortcut: regex tokenizer, not a parser; fine for these dashboards, upgrade if PromQL gets fancier.
    expr = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', " ", expr)
    expr = re.sub(r"\{[^}]*\}|\[[^\]]*\]|\$\{[^}]*\}|\$\w+|\boffset\s+\d+\w+", " ", expr)
    expr = re.sub(r"\b(?:by|without|on|ignoring|group_left|group_right)\s*\([^)]*\)", " ", expr)
    names = re.findall(r"[a-zA-Z_:][a-zA-Z0-9_:]*(?!\s*\()(?![a-zA-Z0-9_:])", expr)
    return {n for n in names if n not in PROMQL_WORDS}


def unproduced_series(root: Path) -> set[tuple[str, str, str]]:
    """(dashboard file, panel title, series) for series no live rule or external source produces."""
    produced = live_records(root)[0] | EXTERNAL_SERIES
    return {
        (f, panel, s)
        for f, _, panel, expr in dashboard_expressions(root)
        for s in series_in_expr(expr)
        if s not in produced
    }


def datasource_uids(root: Path) -> set[tuple[str, str, str]]:
    """(dashboard file, panel title, uid) for every panel/target datasource uid."""
    found = set()
    for name, dash in _dashboards(root):
        for panel in _panels(dash.get("panels", [])):
            for ds in [panel.get("datasource"), *(t.get("datasource") for t in panel.get("targets", []))]:
                uid = ds.get("uid") if isinstance(ds, dict) else None
                if uid and not uid.startswith(("-- ", "$")) and uid != "grafana":
                    found.add((name, panel.get("title", ""), uid))
    return found


def provisioned_uids(root: Path) -> set[str]:
    app = yaml.safe_load((root / PROM_APP).read_text())
    values = yaml.safe_load(app["spec"]["source"]["helm"]["values"])
    extra = _find_key(values, "additionalDataSources") or []
    return {d["uid"] for d in extra if "uid" in d} | IMPLICIT_DATASOURCE_UIDS


def unprovisioned_uids(root: Path) -> set[tuple[str, str, str]]:
    ok = provisioned_uids(root)
    return {t for t in datasource_uids(root) if t[2] not in ok}


# --- real manifests ---------------------------------------------------------


def _drift_msg(what: str, actual: set[Any], known: set[Any]) -> str:
    return (
        f"{what}: new drift {sorted(actual - known)}; "
        f"fixed but still listed (delete the entry from the KNOWN_* constant) {sorted(known - actual)}"
    )


def test_not_vacuous() -> None:
    assert live_records(ROOT)[0]
    assert list(_dashboards(ROOT))
    assert list(dashboard_expressions(ROOT))


def test_reference_and_live_records_match() -> None:
    ref, live = reference_records(ROOT)[0], live_records(ROOT)[0]
    assert ref - live == KNOWN_MISSING_FROM_LIVE, _drift_msg(
        "reference-only records", ref - live, KNOWN_MISSING_FROM_LIVE
    )
    assert not live - ref, f"live records absent from {REFERENCE_RULES}: {sorted(live - ref)}"


def test_reference_and_live_alerts_match() -> None:
    ref, live = reference_records(ROOT)[1], live_records(ROOT)[1]
    assert ref - live == KNOWN_ALERTS_MISSING_FROM_LIVE, _drift_msg(
        "reference-only alerts", ref - live, KNOWN_ALERTS_MISSING_FROM_LIVE
    )
    assert not live - ref, f"live alerts absent from {REFERENCE_RULES}: {sorted(live - ref)}"


def test_live_rules_have_the_reference_expressions() -> None:
    """promtool tests only the reference file, so a fix missing from the live copy would pass (#3724)."""

    def expressions(reference: bool) -> dict[str, str]:
        return {r.get("record") or r["alert"]: " ".join(r["expr"].split()) for r in _rules(ROOT, reference)}

    assert expressions(False) == expressions(True)


def test_live_rule_inputs_are_known_sources() -> None:
    unknown = live_rule_inputs(ROOT) - EXTERNAL_SERIES - live_records(ROOT)[0]
    assert not unknown, f"live rules read series not in EXTERNAL_SERIES: {sorted(unknown)}"


def test_dashboard_series_are_produced() -> None:
    gaps = unproduced_series(ROOT)
    series = {s for _, _, s in gaps}
    detail = sorted(g for g in gaps if g[2] not in KNOWN_UNPRODUCED_SERIES)
    assert series == KNOWN_UNPRODUCED_SERIES, (
        f"new unproduced series (file, panel, series): {detail}; "
        f"fixed but still listed (delete from KNOWN_UNPRODUCED_SERIES): {sorted(KNOWN_UNPRODUCED_SERIES - series)}"
    )


def test_dashboard_datasource_uids_are_provisioned() -> None:
    gaps = unprovisioned_uids(ROOT)
    assert {u for _, _, u in gaps} == KNOWN_UNPROVISIONED_UIDS, (
        f"unprovisioned datasource uids (file, panel, uid): {sorted(gaps)}"
    )


def test_one_dora_dashboard_is_deployed() -> None:
    assert [name for name, _ in _dashboards(ROOT)] == ["dora-metrics-dashboard-configmap.yaml"]


def test_shared_rule_panels_name_their_unit() -> None:
    missing = [
        (panel, rule)
        for _, _, panel, expr in dashboard_expressions(ROOT)
        for rule, unit in SHARED_RULE_UNITS.items()
        # `count(...)` health checks show how many series exist, not the value.
        if rule in expr and not expr.startswith("count(") and unit not in panel
    ]
    assert not missing, f"panel title must state the unit: {missing}"


def test_pipeline_run_time_is_not_shown_as_lead_time() -> None:
    """`dora:lead_time_hours:*` is Tekton run time. DORA's lead time runs from commit to production."""
    panels = {
        panel["title"]: panel.get("description", "")
        for _, dash in _dashboards(ROOT)
        for panel in _panels(dash.get("panels", []))
        for target in panel.get("targets", [])
        if "dora:lead_time_hours:" in target.get("expr", "") and not target["expr"].startswith("count(")
    }
    assert panels, "no panel shows dora:lead_time_hours"
    mislabelled = [title for title in panels if "lead time" in title.lower() or "Pipeline Run Time" not in title]
    assert not mislabelled, f"these panels show pipeline run time but don't say so: {mislabelled}"
    legends = [
        target.get("legendFormat", "")
        for _, dash in _dashboards(ROOT)
        for panel in _panels(dash.get("panels", []))
        for target in panel.get("targets", [])
        if "dora:lead_time_hours:" in target.get("expr", "")
    ]
    assert not [text for text in legends if "lead time" in text.lower()], legends
    unexplained = [title for title, text in panels.items() if "not DORA's change lead time" not in text]
    assert not unexplained, f"the description must say it stands in for lead time: {unexplained}"


# AC-BETA-05: per service, labelled `name` like the Argo CD application.
PER_APP_RULES = {
    "dora:deployment_frequency:rate30d_by_app",
    "dora:change_failure_rate:ratio30d_by_app",
    "dora:change_failure_rate:incident_ratio30d_by_app",  # #1805 criterion 4
    "dora:lead_time_hours:p50_30d_by_app",
    "dora:outage_age_hours:current_by_app",
}


def test_change_failure_rate_panel_shows_the_rate_from_incidents() -> None:
    """#1805 criterion 4: CFR from incidents after deploys sits beside the failed-sync rate."""
    exprs = {expr for _, _, panel, expr in dashboard_expressions(ROOT) if panel == "Change Failure Rate (%)"}
    assert "dora:change_failure_rate:ratio30d" in exprs
    assert "dora:change_failure_rate:incident_ratio30d" in exprs


def test_per_app_rules_are_live_grouped_by_app_and_shown() -> None:
    rules = {r["record"]: r["expr"] for r in _rules(ROOT, False) if "record" in r}
    assert PER_APP_RULES <= set(rules)
    lead_time = rules.pop("dora:lead_time_hours:p50_30d_by_app")
    assert all("by (name)" in rules[name] for name in PER_APP_RULES & set(rules))
    # Tekton has no service label: the name comes from the `<service>-pipeline` convention.
    assert "label_replace(" in lead_time
    assert '"name", "$1", "pipeline", "(.+)-pipeline"' in lead_time
    shown = {s for _, _, _, expr in dashboard_expressions(ROOT) for s in series_in_expr(expr)}
    assert PER_APP_RULES <= shown, f"no panel shows: {sorted(PER_APP_RULES - shown)}"


def test_golden_path_pipelines_follow_the_name_the_lead_time_rule_reads() -> None:
    skeletons = list((ROOT / "templates").glob("*/skeleton/tekton-pipeline.yaml"))
    assert skeletons
    for file in skeletons:
        assert "kind: Pipeline\nmetadata:\n  name: ${{ values.name }}-pipeline\n" in file.read_text(), file


# --- red paths on fixtures --------------------------------------------------


def _fixture(tmp_path: Path, ref: list[str], live: list[str], expr: str, nested: bool = False) -> Path:
    def rules(names: list[str]) -> list[dict[str, str]]:
        return [{"record": n, "expr": "up"} for n in names]

    (tmp_path / REFERENCE_RULES).parent.mkdir(parents=True)
    (tmp_path / REFERENCE_RULES).write_text(yaml.safe_dump({"groups": [{"name": "g", "rules": rules(ref)}]}))
    values = {"x": {"additionalPrometheusRulesMap": {"m": {"groups": [{"name": "g", "rules": rules(live)}]}}}}
    app = {"spec": {"source": {"helm": {"values": yaml.safe_dump(values)}}}}
    (tmp_path / PROM_APP).write_text(yaml.safe_dump(app))
    d = tmp_path / DASHBOARDS_DIR
    d.mkdir(parents=True)
    panel: dict[str, Any] = {"title": "P1", "targets": [{"expr": expr}]}
    if nested:
        panel = {"title": "Row", "panels": [panel]}
    (d / "kustomization.yaml").write_text(yaml.safe_dump({"resources": ["cm.yaml"]}))
    cm = {"data": {"d.json": json.dumps({"title": "D", "panels": [panel]})}}
    (d / "cm.yaml").write_text(yaml.safe_dump(cm))
    return tmp_path


def test_rule_missing_from_live_is_reported(tmp_path: Path) -> None:
    root = _fixture(tmp_path, ["a:b", "c:d"], ["a:b"], "a:b")
    assert reference_records(root)[0] - live_records(root)[0] == {"c:d"}


def test_unproduced_series_is_reported_with_panel(tmp_path: Path) -> None:
    root = _fixture(tmp_path, ["a:b"], ["a:b"], "sum(a:b) + dora_made_up_total")
    assert unproduced_series(root) == {("cm.yaml", "P1", "dora_made_up_total")}


def test_nested_row_panel_target_is_found(tmp_path: Path) -> None:
    root = _fixture(tmp_path, [], [], "up", nested=True)
    assert list(dashboard_expressions(root)) == [("cm.yaml", "D", "P1", "up")]


def test_series_in_expr() -> None:
    cases = {
        'last_over_time(dora_cfr_pct{team_id=~"$team_id"}[$window]) * 100': {"dora_cfr_pct"},
        'histogram_quantile(0.5, sum(tekton_x_bucket{status="success"}) by (le)) / 3600': {"tekton_x_bucket"},
        "count(dora:lead_time_hours:p50_30d) or vector(0)": {"dora:lead_time_hours:p50_30d"},
        "(sum(a_total) - count(count by (name) (a_total))) / count(count by (name) (a_total))": {"a_total"},
        'avg(time() - ALERTS_FOR_STATE{alertname="X"}) or vector(0)': {"ALERTS_FOR_STATE"},
        'sum(increase(argocd_app_sync_total{phase="Failed"}[30d])) / sum(rate(b[${__interval}]))': {
            "argocd_app_sync_total",
            "b",
        },
    }
    for expr, expected in cases.items():
        assert series_in_expr(expr) == expected, expr


def test_lead_time_rules_cover_30_days_not_the_life_of_tekton() -> None:
    for ref in (True, False):
        rules = {r["record"]: r["expr"] for r in _rules(ROOT, ref) if "record" in r}
        # The reference rules read Tekton's buckets through a helper that also removes canary runs (#3057).
        helper = rules.get("dora:pipelinerun_duration_bucket_all:increase30d", "")
        for name in ("dora:lead_time_hours:p50_30d", "dora:lead_time_hours:p50_30d_by_app"):
            expr = rules[name] + helper
            assert "increase(tekton_pipelines_controller_pipelinerun_duration_seconds_bucket{" in expr, name
            assert "[30d]" in expr, name


def test_open_outage_age_is_not_labelled_recovery_time() -> None:
    config = (ROOT / DASHBOARDS_DIR / "dora-metrics-dashboard-configmap.yaml").read_text()
    for wrong in ("FDRT Band", "Mean time to restore"):
        assert wrong not in config, wrong
    assert "Current Outage Age" in config
    # Only a panel that reads the recovery time rule may say recovery time (#3032, #3033).
    for _, _, panel, expr in dashboard_expressions(ROOT):
        if "Recovery Time" in panel:
            assert expr.startswith("dora:fdrt_hours:"), (panel, expr)
        if "outage_age" in expr:
            assert "Recovery" not in panel, panel


def _rows(dash: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Panels under each row, in the order Grafana lists them (rows here are not collapsed)."""
    rows: dict[str, list[dict[str, Any]]] = {}
    current = ""
    for panel in dash["panels"]:
        if panel.get("type") == "row":
            current = panel["title"]
            rows[current] = list(panel.get("panels", []))
        else:
            rows.setdefault(current, []).append(panel)
    return rows


def test_five_metrics_row_has_recovery_time_and_reliability_and_rework_is_not_dora() -> None:
    """#3033: the five DORA 2026 metrics in one row, rework rate on its own panel not labelled DORA."""
    ((_, dash),) = list(_dashboards(ROOT))
    rows = _rows(dash)
    five = next(title for title in rows if "Five Key Metrics" in title)
    exprs = {t["expr"] for p in rows[five] for t in p.get("targets", [])}
    for rule in (
        "dora:deployment_frequency:rate30d",
        "dora:lead_time_hours:p50_30d",
        "dora:change_failure_rate:ratio30d",
        "dora:fdrt_hours:avg30d",
        "dora:availability:ratio30d_by_service",
    ):
        assert rule in exprs, f"{rule} not in the {five!r} row"
    assert "dora:rework_rate:ratio" not in exprs
    rework = [(row, p) for row, panels in rows.items() for p in panels
              if any("dora:rework_rate:ratio" in t.get("expr", "") for t in p.get("targets", []))]  # fmt: skip
    assert rework
    for row, panel in rework:
        for text in (row, panel["title"], panel.get("description", "")):
            assert "DORA" not in text, (row, panel["title"])


def test_outage_age_is_not_published_as_recovery_time() -> None:
    # dora:fdrt_hours:* is the length of change-caused incidents that cleared (#3032), never the age of open outages.
    for ref in (True, False):
        rules = [r for r in _rules(ROOT, ref) if "record" in r]
        records = {r["record"] for r in rules}
        assert {"dora:outage_age_hours:current", "dora:outage_age_hours:current_by_app"} <= records
        fdrt = [r for r in rules if r["record"].startswith("dora:fdrt_hours")]
        assert {r["record"] for r in fdrt} == {"dora:fdrt_hours:avg30d", "dora:fdrt_hours:avg30d_by_app"}
        for rule in fdrt:
            assert "outage_age" not in rule["expr"]
            assert "dora:change_incident_recovery_seconds:by_app" in rule["expr"]


def test_prometheus_keeps_more_data_than_the_longest_rule_window() -> None:
    # The lead time rules also read the day before their 30-day window.
    app = yaml.safe_load((ROOT / PROM_APP).read_text())
    values = yaml.safe_load(app["spec"]["source"]["helm"]["values"])
    retention = _find_key(values, "retention")
    assert retention.endswith("d") and int(retention[:-1]) > 31, retention


@pytest.mark.parametrize("reference", [True, False], ids=["reference", "live"])
def test_the_30_day_rules_run_rarely_enough_to_spare_the_disk(reference: bool) -> None:
    """Every 30s their 30-day reads kept Prometheus's 20Gi disk saturated (NodeDiskIOSaturation, 2026-12-22)."""
    if reference:
        groups = yaml.safe_load((ROOT / REFERENCE_RULES).read_text())["groups"]
    else:
        app = yaml.safe_load((ROOT / PROM_APP).read_text())
        values = yaml.safe_load(app["spec"]["source"]["helm"]["values"])
        groups = _find_key(values, "additionalPrometheusRulesMap")["dora-metrics"]["groups"]
    interval = next(g["interval"] for g in groups if g["name"] == "dora-metrics")
    assert interval.endswith("m"), interval
    minutes = int(interval[:-1])
    # At least 2m to cut the reads; under the 5m lookback so the records never go stale between passes; and
    # short enough that the 60s-600s window in dora:change_incident:by_app is seen at least twice.
    assert 2 <= minutes <= 4, interval


def test_no_open_outage_is_not_shown_as_a_performance_band() -> None:
    panels = [
        p
        for _, dash in _dashboards(ROOT)
        for p in _panels(dash["panels"])
        if any(t.get("expr") == "dora:outage_age_hours:current" for t in p.get("targets", []))
    ]
    assert panels
    for panel in panels:
        title = panel["title"]
        assert "Band" not in title and "Elite" not in panel["description"], title
        defaults = panel["fieldConfig"]["defaults"]
        assert "green" not in [s["color"] for s in defaults["thresholds"]["steps"]], title
        assert defaults["mappings"][0]["options"]["0"]["text"] == "No open outage", title


def test_dora_dashboard_has_no_duplicate_panels_or_wrong_frequency_unit() -> None:
    for name, dash in _dashboards(ROOT):
        ids = [p["id"] for p in _panels(dash["panels"])]
        assert len(ids) == len(set(ids)), f"{name}: duplicate panel ids in {sorted(ids)}"
        assert "Deployments / 30d" not in json.dumps(dash), f"{name}: the rule is per day"


# Grafana 13.4.0 alert list panel (public/app/plugins/panel/alertlist/types.ts):
# the Alertmanager-list keys (active, inhibited, suppressed, unprocessed) are gone (#3168).
GRAFANA_13_ALERTLIST_STATES = {"firing", "pending", "recovering", "noData", "normal", "error"}


def test_alert_list_panels_use_grafana_13_state_keys_and_alerts_that_exist() -> None:
    live = [r for r in _rules(ROOT, False) if "alert" in r]
    assert live, "no live alert rules found"
    matchers = {f'{k}="{v}"' for r in live for k, v in r.get("labels", {}).items()}
    found = 0
    for name, dash in _dashboards(ROOT):
        for panel in _panels(dash["panels"]):
            if panel.get("type") != "alertlist":
                continue
            found += 1
            opts = panel["options"]
            where = f"{name}: {panel['title']}"
            assert set(opts["stateFilter"]) <= GRAFANA_13_ALERTLIST_STATES, where
            assert opts["stateFilter"].get("firing") is True, f"{where}: must show firing alerts"
            assert opts["groupMode"] in {"default", "custom"}, where
            assert "groupByMode" not in opts, f"{where}: Grafana 12 option"
            assert opts["alertInstanceLabelFilter"] in matchers, f"{where}: filter matches no live alert label"
    assert found, "no alertlist panel found"
