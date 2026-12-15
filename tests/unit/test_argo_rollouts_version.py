"""Argo Rollouts runs the release with the fewest high or critical image findings (#3054)."""

from pathlib import Path

import yaml

APPLICATION = Path(__file__).resolve().parents[2] / "platform/apps/argo-rollouts/argo-rollouts-application.yaml"


def test_chart_carries_rollouts_1_11_0() -> None:
    """v1.10.0 had 16 high or critical findings, v1.11.0 has 1 (Trivy, 2026-12-15). Chart 2.44.0 is v1.11.0."""
    source = yaml.safe_load(APPLICATION.read_text())["spec"]["source"]
    assert source["chart"] == "argo-rollouts"
    assert source["targetRevision"] == "2.44.0"
