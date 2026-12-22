"""Checks for dora_metrics.feature (AC-BETA-05): the DORA dashboard Grafana loads, and the values behind it.

Grafana's own API needs a Grafana sign-in (#3052), so the dashboard is read as Grafana loads it: from the
ConfigMap its dashboard sidecar provisions (platform/apps/grafana-dashboards). The values come from the DORA plane
(scripts/validate-golden-path-dora.sh), which the nightly verification already runs, so the journey and the plane
judge a service the same way.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONFIGMAP = ("monitoring", "grafana-dashboard-dora-metrics", "dora-metrics.json")
# The four DORA metrics and the per-service recording rule (ADR-038) each one's panel must query.
METRICS = {
    "deployment frequency": "dora:deployment_frequency:rate30d_by_app",
    "lead time": "dora:lead_time_hours:p50_30d_by_app",
    "change failure rate": "dora:change_failure_rate:ratio30d_by_app",
    "time to restore": "dora:outage_age_hours:current_by_app",
}


def provisioned_dashboard() -> dict:
    """The DORA dashboard JSON from the ConfigMap Grafana provisions it from."""
    namespace, name, key = CONFIGMAP
    out = subprocess.run(
        ["kubectl", "get", "configmap", name, "-n", namespace, "-o", "json"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return dashboard_from_configmap(json.loads(out), key)


def dashboard_from_configmap(configmap: dict, key: str = CONFIGMAP[2]) -> dict:
    data = configmap.get("data", {})
    if key not in data:
        raise KeyError(f"the ConfigMap has no {key}")
    return json.loads(data[key])


def queries(dashboard: dict) -> list[str]:
    """Every panel query, rows' nested panels included."""
    found: list[str] = []
    stack = list(dashboard.get("panels", []))
    while stack:
        panel = stack.pop()
        stack.extend(panel.get("panels", []))
        found.extend(t["expr"] for t in panel.get("targets", []) if t.get("expr"))
    return found


def missing_metrics(dashboard: dict) -> list[str]:
    """The DORA metrics with no panel querying their per-service rule for the selected service."""
    exprs = queries(dashboard)
    return [name for name, rule in METRICS.items() if not any(rule in e and "$app" in e for e in exprs)]


def sample_data_panels(dashboard: dict) -> list[str]:
    """Panels that draw from Grafana's TestData source instead of Prometheus."""
    bad = []
    stack = list(dashboard.get("panels", []))
    while stack:
        panel = stack.pop()
        stack.extend(panel.get("panels", []))
        sources = [panel.get("datasource")] + [t.get("datasource") for t in panel.get("targets", [])]
        if any(isinstance(s, dict) and "testdata" in str(s.get("type", "")).lower() for s in sources):
            bad.append(panel.get("title", "untitled"))
    return bad


def dora_plane(service: str) -> subprocess.CompletedProcess[str]:
    """The DORA plane for service: Prometheus has a value from Fawkes's own recording rules."""
    script = ROOT / "scripts" / "validate-golden-path-dora.sh"
    env = {**os.environ, "APP_REPO": f"uFawkes/{service}"}
    return subprocess.run(
        ["bash", str(script), "--service", service], capture_output=True, text=True, cwd=ROOT, env=env, check=False
    )
