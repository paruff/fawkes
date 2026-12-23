"""The Barman Cloud Plugin backs up the shared Postgres cluster (#3486, task 2).

CloudNativePG 1.30 deprecates its built-in object-store backup and 1.32 removes it, so backups go through the
plugin. The plugin must run in the operator's namespace, after the operator, and uses cert-manager for the TLS
between them. It's a Helm chart, so it is listed in the platform-applications ApplicationSet.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PG = ROOT / "platform" / "apps" / "postgresql"
PLUGIN = PG / "barman-cloud-plugin-application.yaml"
OPERATOR = PG / "cloudnativepg-operator-application.yaml"
APPSET = ROOT / "platform" / "bootstrap" / "platform-applicationset.yaml"


def _app(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


def test_plugin_chart_and_image_are_pinned() -> None:
    source = _app(PLUGIN)["spec"]["source"]
    assert source["repoURL"] == "https://cloudnative-pg.github.io/charts"
    assert source["chart"] == "plugin-barman-cloud"
    assert source["targetRevision"] == "0.9.0"
    values = yaml.safe_load(source["helm"]["values"])
    assert values["image"]["tag"] == "v0.16.0"


def test_plugin_runs_in_the_operators_namespace_after_it() -> None:
    plugin, operator = _app(PLUGIN), _app(OPERATOR)
    assert plugin["spec"]["destination"]["namespace"] == operator["spec"]["destination"]["namespace"]
    wave = int(plugin["metadata"]["annotations"]["argocd.argoproj.io/sync-wave"])
    assert wave > int(operator["metadata"]["annotations"]["argocd.argoproj.io/sync-wave"])


def test_plugin_declares_requests_and_limits_and_keeps_cert_manager_tls() -> None:
    values = yaml.safe_load(_app(PLUGIN)["spec"]["source"]["helm"]["values"])
    assert set(values["resources"]) == {"requests", "limits"}
    assert {"cpu", "memory"} <= set(values["resources"]["requests"])
    assert values.get("certificate", {}).get("createIssuer", True) is True


def test_plugin_is_generated_by_the_platform_applicationset() -> None:
    assert '- path: "platform/apps/postgresql/barman-cloud-plugin-application.yaml"' in APPSET.read_text()
