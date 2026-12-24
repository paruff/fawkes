"""Backstage's Helm values land where the chart reads them, and its config says what the platform relies on.

Replaces the configuration scenarios of tests/bdd/features/backstage-deployment.feature and backstage-techdocs.feature.
Live checks (pods ready, health endpoints, what the deployed Deployment actually has) are in tests/smoke/test_backstage.py.
"""

from functools import cache
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
APP = REPO_ROOT / "platform/apps/backstage/backstage-application.yaml"
APP_CONFIG = REPO_ROOT / "platform/apps/backstage/app-config.yaml"

# Keys the backstage chart reads, from `helm show values backstage/backstage --version CHART_VERSION`.
# Re-derive both sets when the chart version in the Application changes.
CHART_VERSION = "2.11.0"
CHART_TOP_LEVEL = frozenset(
    {
        "backstage",
        "clusterDomain",
        "commonAnnotations",
        "commonLabels",
        "diagnosticMode",
        "extraDeploy",
        "fullnameOverride",
        "global",
        "httpRoute",
        "ingress",
        "kubeVersion",
        "metrics",
        "nameOverride",
        "networkPolicy",
        "postgresql",
        "service",
        "serviceAccount",
    }
)
CHART_BACKSTAGE_KEYS = frozenset(
    {
        "affinity",
        "annotations",
        "appConfig",
        "args",
        "autoscaling",
        "command",
        "containerPorts",
        "containerSecurityContext",
        "extraAppConfig",
        "extraContainers",
        "extraEnvVars",
        "extraEnvVarsCM",
        "extraEnvVarsSecrets",
        "extraPorts",
        "extraVolumeMounts",
        "extraVolumes",
        "hostAliases",
        "image",
        "initContainers",
        "installDir",
        "lifecycleHooks",
        "livenessProbe",
        "nodeSelector",
        "pdb",
        "podAnnotations",
        "podLabels",
        "podSecurityContext",
        "priorityClassName",
        "readinessProbe",
        "replicas",
        "resources",
        "revisionHistoryLimit",
        "startupProbe",
        "strategy",
        "terminationGracePeriodSeconds",
        "tolerations",
        "topologySpreadConstraints",
    }
)


@cache
def application() -> dict:
    return yaml.safe_load(APP.read_text())


@cache
def values() -> dict:
    return yaml.safe_load(application()["spec"]["source"]["helm"]["values"])


@cache
def app_config() -> dict:
    """The app-config.yaml carried by the `backstage-app-config` ConfigMap."""
    configmap = next(d for d in yaml.safe_load_all(APP_CONFIG.read_text()) if d and d["kind"] == "ConfigMap")
    return yaml.safe_load(configmap["data"]["app-config.yaml"])


def test_chart_version_is_the_one_the_key_lists_were_taken_from() -> None:
    assert application()["spec"]["source"]["targetRevision"] == CHART_VERSION


def test_keys_under_backstage_are_ones_the_chart_reads() -> None:
    assert set(values()["backstage"]) <= CHART_BACKSTAGE_KEYS


def test_no_top_level_value_is_ignored_by_the_chart() -> None:
    assert sorted(set(values()) - CHART_TOP_LEVEL) == []


@pytest.mark.parametrize("probe", ["livenessProbe", "readinessProbe"])
def test_probes_use_backstages_health_endpoints(probe: str) -> None:
    path = (values().get("backstage", {}).get(probe) or values()[probe])["httpGet"]["path"]
    assert path.startswith("/.backstage/health/v1/")


def test_startup_waits_for_readiness_and_restarts_a_backend_that_never_gets_ready() -> None:
    """The chart's default startup probe checks liveness, which passes even when the backend failed to start."""
    probe = values()["backstage"]["startupProbe"]
    assert probe["httpGet"]["path"] == "/.backstage/health/v1/readiness"
    window = probe["periodSeconds"] * probe["failureThreshold"]
    assert 180 <= window <= 600, f"start-up window is {window}s"


def test_image_tag_is_pinned() -> None:
    assert values()["backstage"]["image"]["tag"] not in {"", "latest"}


HOST = "backstage.platform.ufawkes.dev"


def test_ingress_serves_backstage_over_https_with_a_trusted_certificate() -> None:
    """Platform UIs are reachable only over HTTPS with GitHub sign-in (#2437, #2629)."""
    ingress = values()["ingress"]
    assert ingress["enabled"] is True
    assert ingress["host"] == HOST
    assert ingress["annotations"]["cert-manager.io/cluster-issuer"] == "letsencrypt-prod"
    assert ingress["annotations"]["nginx.ingress.kubernetes.io/ssl-redirect"] == "true"
    assert ingress["tls"]["enabled"] is True
    assert ingress["tls"]["secretName"] == "backstage-tls"


def test_backstage_knows_its_own_https_address() -> None:
    """GitHub sign-in redirects to baseUrl, so it must match the OAuth app's callback host."""
    config = values()["backstage"]["appConfig"]
    assert config["app"]["baseUrl"] == f"https://{HOST}"
    assert config["backend"]["baseUrl"] == f"https://{HOST}"
    assert config["backend"]["cors"]["origin"] == f"https://{HOST}"


def test_metrics_service_monitor_is_off() -> None:
    """Backstage serves its app shell on /metrics, so the target could never be up (#2719)."""
    assert values()["metrics"]["serviceMonitor"]["enabled"] is False


def test_techdocs_is_built_and_published_locally_to_the_mounted_directory() -> None:
    techdocs = app_config()["techdocs"]
    assert techdocs["builder"] == "local"
    assert techdocs["generator"]["runIn"] == "local"
    assert techdocs["publisher"]["type"] == "local"
    assert techdocs["publisher"]["local"]["publishDirectory"] == "/app/techdocs"


def test_a_writable_volume_is_mounted_at_the_techdocs_directory() -> None:
    backstage = values()["backstage"]
    mounts = backstage.get("extraVolumeMounts", [])
    declared = {v["name"] for v in backstage.get("extraVolumes", [])}
    assert any(m["mountPath"] == "/app/techdocs" and m["name"] in declared and not m.get("readOnly") for m in mounts)


def test_the_platform_component_and_system_carry_a_techdocs_ref() -> None:
    docs = {
        (d["kind"], d["metadata"]["name"]): d
        for d in yaml.safe_load_all((REPO_ROOT / "catalog-info.yaml").read_text())
        if d
    }
    for key in (("Component", "backstage"), ("System", "fawkes-platform")):
        assert "backstage.io/techdocs-ref" in docs[key]["metadata"]["annotations"], key


def test_the_techdocs_source_the_root_component_points_at_exists() -> None:
    assert (REPO_ROOT / "mkdocs.yml").exists()


def test_catalog_persists_in_postgres_with_credentials_from_a_sealed_secret() -> None:
    database = app_config()["backend"]["database"]
    assert database["client"] == "pg"
    assert database["connection"]["host"].startswith("${")  # injected, not hard-coded
    assert (REPO_ROOT / "platform/apps/postgresql/secrets/db-backstage-credentials-sealed.yaml").exists()


def test_the_shared_postgres_cluster_creates_the_backstage_role() -> None:
    cluster = (REPO_ROOT / "platform/apps/postgresql/db-shared-dev-cluster.yaml").read_text()
    assert "backstage_user" in cluster and "db-backstage-credentials" in cluster


def test_backstage_verifies_the_postgres_server_certificate() -> None:
    """Without `ssl` Backstage talks to Postgres in plaintext, which blocks enforcing TLS there (#2824)."""
    backstage = values()["backstage"]
    ssl = backstage["appConfig"]["backend"]["database"]["connection"].get("ssl")
    assert ssl, "Backstage connects to Postgres without TLS"
    assert ssl.get("rejectUnauthorized", True) is True
    ca_file = Path(ssl["ca"]["$file"])
    mount = next(m for m in backstage["extraVolumeMounts"] if Path(m["mountPath"]) == ca_file.parent)
    assert mount["readOnly"] is True
    secret = next(v for v in backstage["extraVolumes"] if v["name"] == mount["name"])["secret"]
    assert secret["secretName"] == "db-shared-dev-ca"
    # Only the certificate: the Secret also holds ca.key, which signs server and client certificates.
    assert secret["items"] == [{"key": "ca.crt", "path": ca_file.name}]
