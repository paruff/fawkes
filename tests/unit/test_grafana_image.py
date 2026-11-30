"""Grafana runs a supported release whose plugins are the image's own (#2382, #2130)."""

from pathlib import Path

import yaml

APPLICATION = Path(__file__).resolve().parents[2] / "platform/apps/prometheus/prometheus-application.yaml"


def grafana() -> dict:
    """The Grafana values of the one Grafana the platform installs."""
    helm = yaml.safe_load(APPLICATION.read_text())["spec"]["source"]["helm"]
    values = helm.get("valuesObject") or yaml.safe_load(helm["values"])
    return values["grafana"]


def test_image_is_the_patched_release() -> None:
    assert grafana()["image"]["tag"] == "13.3.2"


def test_no_angular_plugin_is_installed() -> None:
    """Grafana 12 and later refuse to load Angular plugins."""
    assert "grafana-piechart-panel" not in grafana().get("plugins", [])


def test_bundled_plugins_are_not_updated_at_startup() -> None:
    """Auto-update fetches whatever is newest, and the root filesystem is read-only (#2130)."""
    assert grafana()["grafana.ini"]["plugins"]["preinstall_auto_update"] is False
