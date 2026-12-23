"""Prometheus scrapes ingress-nginx, so the availability rule has requests to count (#3031).

`dora:availability:ratio30d_by_service` reads `nginx_ingress_controller_requests`. The chart exposes the metrics
port, but nothing scraped it: the ServiceMonitor was off and the controller carries no scrape annotations.
kube-prometheus-stack selects every ServiceMonitor (`serviceMonitorSelectorNilUsesHelmValues: false`), so turning the
chart's own ServiceMonitor on is enough.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "platform" / "apps" / "ingress-nginx" / "ingress-nginx-application.yaml"
PROM = ROOT / "platform" / "apps" / "prometheus" / "prometheus-application.yaml"


def _metrics() -> dict:
    values = yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["valuesObject"]
    return values["controller"]["metrics"]


def test_controller_metrics_are_scraped_by_a_service_monitor() -> None:
    metrics = _metrics()
    assert metrics.get("enabled") is True
    assert metrics.get("serviceMonitor", {}).get("enabled") is True


def test_prometheus_selects_every_service_monitor() -> None:
    assert "serviceMonitorSelectorNilUsesHelmValues: false" in PROM.read_text()
