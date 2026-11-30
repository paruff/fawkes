"""The per-node collector can displace ordinary pods, so a full node still gets its agent (#2384)."""

from pathlib import Path

import yaml

APP = Path(__file__).resolve().parents[2] / "platform/apps/opentelemetry/otel-collector-application.yaml"


def test_agent_uses_a_priority_class_defined_here() -> None:
    """Above ordinary pods (priority 0), well below Kubernetes' system classes."""
    values = yaml.safe_load(yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["values"])
    classes = {
        m["metadata"]["name"]: m
        for m in (yaml.safe_load(raw) if isinstance(raw, str) else raw for raw in values.get("extraManifests", []))
        if m["kind"] == "PriorityClass"
    }
    chosen = classes[values["priorityClassName"]]
    assert 0 < chosen["value"] < 2_000_000_000
    assert chosen.get("globalDefault", False) is False
