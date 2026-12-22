"""tests/acceptance/member_journeys/dora.py: the provisioned DORA dashboard and the DORA plane call. No cluster."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "tests" / "acceptance" / "member_journeys" / "dora.py"
_spec = importlib.util.spec_from_file_location("dora", MODULE)
assert _spec is not None and _spec.loader is not None
dora = importlib.util.module_from_spec(_spec)
sys.modules["dora"] = dora
_spec.loader.exec_module(dora)

CONFIGMAP = ROOT / "platform" / "apps" / "grafana-dashboards" / "dora-metrics-dashboard-configmap.yaml"


def _repo_configmap() -> dict:
    return next(d for d in yaml.safe_load_all(CONFIGMAP.read_text()) if d and d.get("kind") == "ConfigMap")


def _panel(title: str, expr: str, datasource: dict | None = None) -> dict:
    return {"title": title, "datasource": datasource, "targets": [{"expr": expr}]}


def test_the_configmap_in_the_repo_is_the_one_the_journey_reads() -> None:
    cm = _repo_configmap()
    namespace, name, _ = dora.CONFIGMAP
    assert (cm["metadata"]["namespace"], cm["metadata"]["name"]) == (namespace, name)


def test_the_repo_dashboard_shows_all_four_metrics_per_service() -> None:
    assert dora.missing_metrics(dora.dashboard_from_configmap(_repo_configmap())) == []


def test_the_repo_dashboard_draws_no_sample_data() -> None:
    assert dora.sample_data_panels(dora.dashboard_from_configmap(_repo_configmap())) == []


def test_a_missing_key_is_an_error_not_an_empty_dashboard() -> None:
    with pytest.raises(KeyError):
        dora.dashboard_from_configmap({"data": {}})


def test_a_metric_queried_only_across_services_counts_as_missing() -> None:
    dashboard = {
        "panels": [
            _panel("DF", 'dora:deployment_frequency:rate30d_by_app{name=~"$app"}'),
            _panel("LT", "dora:lead_time_hours:p50_30d_by_app"),
            {"title": "row", "panels": [_panel("CFR", 'dora:change_failure_rate:ratio30d_by_app{name=~"$app"}')]},
        ]
    }
    assert dora.missing_metrics(dashboard) == ["lead time", "time to restore"]


def test_a_testdata_panel_is_reported() -> None:
    dashboard = {"panels": [_panel("fake", "", {"type": "grafana-testdata-datasource"}), _panel("real", "x")]}
    assert dora.sample_data_panels(dashboard) == ["fake"]


def test_dora_plane_runs_the_plane_for_the_service(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = tmp_path / "scripts" / "validate-golden-path-dora.sh"
    script.parent.mkdir()
    script.write_text('echo "$APP_REPO $*"; exit 1\n')
    monkeypatch.setattr(dora, "ROOT", tmp_path)
    result = dora.dora_plane("nodejs-fawkes-path")
    assert result.stdout.strip() == "uFawkes/nodejs-fawkes-path --service nodejs-fawkes-path"
    assert result.returncode == 1


def test_provisioned_dashboard_reads_the_configmap(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []

    def fake_run(cmd: list[str], **kwargs: object) -> object:
        calls.append(cmd)
        return type("R", (), {"stdout": json.dumps(_repo_configmap())})()

    monkeypatch.setattr(dora.subprocess, "run", fake_run)
    assert dora.provisioned_dashboard()["uid"] == "ufawkesobs-dora-metrics"
    assert calls == [
        ["kubectl", "get", "configmap", "grafana-dashboard-dora-metrics", "-n", "monitoring", "-o", "json"]
    ]
