"""Chaos Mesh runs the release with the fewest high or critical image findings (#3054)."""

from pathlib import Path

import yaml

APPLICATION = Path(__file__).resolve().parents[2] / "platform/apps/chaos-mesh/chaos-mesh-application.yaml"


def test_chart_is_the_current_patch_release() -> None:
    """2.8.4 images carried 370 high or critical findings in total; 2.8.10 carries 150 (Trivy, 2026-12-15)."""
    source = yaml.safe_load(APPLICATION.read_text())["spec"]["source"]
    assert source["chart"] == "chaos-mesh"
    assert source["targetRevision"] == "2.8.10"


def test_images_stay_on_ghcr() -> None:
    """Chart 2.8.10 defaults to cr.chaos-mesh.dev; the scanned and approved images are the ghcr.io ones."""
    values = yaml.safe_load(APPLICATION.read_text())["spec"]["source"]["helm"]["valuesObject"]
    assert values["images"]["registry"] == "ghcr.io"
