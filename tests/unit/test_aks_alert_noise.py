"""Alerts that fire forever on AKS are noise in the alert channel, not signal."""

from pathlib import Path

import pytest
import yaml

APPS = Path(__file__).resolve().parents[2] / "platform/apps"


def values() -> dict:
    app = yaml.safe_load((APPS / "prometheus/prometheus-application.yaml").read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])


def millicores(cpu: str) -> int:
    return int(cpu[:-1]) if cpu.endswith("m") else int(float(cpu) * 1000)


@pytest.mark.parametrize("component", ["kubeControllerManager", "kubeScheduler", "kubeProxy", "kubeEtcd"])
def test_aks_managed_components_are_not_scraped(component: str) -> None:
    """AKS hides these; enabled, their absent() rules fire as critical around the clock."""
    assert values()[component]["enabled"] is False


@pytest.mark.parametrize(
    ("path", "floor"),
    [(("prometheus-node-exporter",), 250), (("grafana", "sidecar"), 200)],
)
def test_throttled_containers_have_cpu_headroom(path: tuple[str, ...], floor: int) -> None:
    """At 100m both were throttled 25-55% (CPUThrottlingHigh), seen 2026-12-12 to 2026-12-19."""
    section = values()
    for key in path:
        section = section[key]
    assert millicores(section["resources"]["limits"]["cpu"]) >= floor
