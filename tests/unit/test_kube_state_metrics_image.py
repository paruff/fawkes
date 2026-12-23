"""kube-state-metrics runs the release with no high or critical image finding (#3120, AC-BETA-06)."""

from pathlib import Path

import yaml

APPLICATION = Path(__file__).resolve().parents[2] / "platform/apps/prometheus/prometheus-application.yaml"


def test_image_is_the_patched_release() -> None:
    """Chart 93.11.1 defaults to v2.20.0, which carries the critical CVE-2026-37236."""
    helm = yaml.safe_load(APPLICATION.read_text())["spec"]["source"]["helm"]
    assert yaml.safe_load(helm["values"])["kube-state-metrics"]["image"]["tag"] == "v2.21.0"
