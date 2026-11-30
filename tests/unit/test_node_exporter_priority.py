"""node-exporter can displace ordinary pods, so a full node does not stall its rollout (#1735)."""

from pathlib import Path

import yaml

APPS = Path(__file__).resolve().parents[2] / "platform/apps"


def values(application: str) -> dict:
    return yaml.safe_load(yaml.safe_load((APPS / application).read_text())["spec"]["source"]["helm"]["values"])


def test_node_exporter_shares_the_node_agent_priority_class() -> None:
    """The class is defined by the OTel collector Application (#2384)."""
    chosen = values("prometheus/prometheus-application.yaml")["prometheus-node-exporter"].get("priorityClassName")
    assert chosen == values("opentelemetry/otel-collector-application.yaml")["priorityClassName"]
