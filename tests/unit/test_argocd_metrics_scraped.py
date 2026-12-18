"""Argo CD is scraped on a new cluster, which deployment frequency depends on (#1808).

The Argo CD chart renders no ServiceMonitor when the CRD is missing, and Terraform installs
Argo CD before Prometheus creates it. So the Prometheus app owns the monitors, once.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PROM_APP = ROOT / "platform/apps/prometheus/prometheus-application.yaml"
ARGOCD_VALUES = ROOT / "infra/terraform/argocd/values.yaml"


def test_prometheus_app_monitors_each_argocd_metrics_service() -> None:
    """The controller, server and repo server each have a monitor."""
    values = yaml.safe_load(yaml.safe_load(PROM_APP.read_text())["spec"]["source"]["helm"]["values"])
    monitors = values["prometheus"].get("additionalServiceMonitors", [])
    selected = {m["selector"]["matchLabels"]["app.kubernetes.io/name"] for m in monitors}
    # Labels the chart puts on its metrics Services; the controller's is not like the others.
    assert selected == {"argocd-metrics", "argocd-server-metrics", "argocd-repo-server-metrics"}
    for monitor in monitors:
        assert monitor["namespaceSelector"] == {"matchNames": ["argocd"]}
        assert [e["port"] for e in monitor["endpoints"]] == ["http-metrics"]


def test_terraform_does_not_also_create_them() -> None:
    """A second monitor would scrape the same targets twice, into the same series."""
    values = yaml.safe_load(ARGOCD_VALUES.read_text())
    for component in ("server", "controller", "repoServer"):
        assert values[component]["metrics"]["enabled"] is True
        assert not values[component]["metrics"].get("serviceMonitor", {}).get("enabled", False)


def test_no_unapplied_duplicate_monitors() -> None:
    """The Prometheus Application owns the monitors; no manual copy should drift from it."""
    assert not (ROOT / "platform/apps/prometheus/servicemonitors.yaml").exists()
    readme = (ROOT / "platform/apps/prometheus/README.md").read_text()
    assert "kubectl apply -f platform/apps/prometheus/servicemonitors.yaml" not in readme
    assert "`servicemonitors.yaml`" not in readme
