"""The collector runs the image its chart was released with (ADR-040, #2384)."""

from pathlib import Path

import yaml

APP = Path(__file__).resolve().parents[2] / "platform/apps/opentelemetry/otel-collector-application.yaml"


def test_no_image_tag_override() -> None:
    """An override once held the collector fifty releases behind its chart."""
    values = yaml.safe_load(yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["values"])
    assert values["image"] == {"repository": "otel/opentelemetry-collector-contrib"}
