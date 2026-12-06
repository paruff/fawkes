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


@pytest.mark.xfail(
    strict=True,
    reason="Eleven values sit at the top level, where the chart ignores them: replicaCount, resources, securityContext, "
    "podSecurityContext, livenessProbe, readinessProbe, affinity, podDisruptionBudget, extraEnvVars, extraVolumes and "
    "extraVolumeMounts. The deployed Backstage therefore has one replica, no resource requests or limits, no security "
    "context, no PDB and no techdocs volume. Move them under `backstage:` (replicaCount becomes backstage.replicas, "
    "securityContext becomes backstage.containerSecurityContext, podDisruptionBudget becomes backstage.pdb).",
)
def test_no_top_level_value_is_ignored_by_the_chart() -> None:
    assert sorted(set(values()) - CHART_TOP_LEVEL) == []


@pytest.mark.xfail(
    strict=True,
    reason="The probe path in the values is /healthcheck, which Backstage does not serve (it returns the HTML app shell). "
    "Backstage's endpoints are /.backstage/health/v1/liveness and /readiness. Dormant today because the probes sit at "
    "the ignored top level and the chart's defaults apply; it would break the pod the day the probes are moved.",
)
@pytest.mark.parametrize("probe", ["livenessProbe", "readinessProbe"])
def test_probes_use_backstages_health_endpoints(probe: str) -> None:
    path = (values().get("backstage", {}).get(probe) or values()[probe])["httpGet"]["path"]
    assert path.startswith("/.backstage/health/v1/")


def test_image_tag_is_pinned() -> None:
    assert values()["backstage"]["image"]["tag"] not in {"", "latest"}


def test_there_is_deliberately_no_public_ingress() -> None:
    """The image matches published advisories (#2375); it is reached by port-forward. The old feature expected TLS ingress."""
    assert values()["ingress"]["enabled"] is False


def test_metrics_service_monitor_is_enabled() -> None:
    assert values()["metrics"]["serviceMonitor"]["enabled"] is True


def test_techdocs_is_built_and_published_locally_to_the_mounted_directory() -> None:
    techdocs = app_config()["techdocs"]
    assert techdocs["builder"] == "local"
    assert techdocs["generator"]["runIn"] == "local"
    assert techdocs["publisher"]["type"] == "local"
    assert techdocs["publisher"]["local"]["publishDirectory"] == "/app/techdocs"


@pytest.mark.xfail(
    strict=True,
    reason="The Application's values declare no techdocs volume (only the unused platform/apps/backstage/values.yaml does), so "
    "/app/techdocs is the container's own layer and generated docs vanish on every restart. Add a volume under "
    "backstage.extraVolumes mounted at the publishDirectory.",
)
def test_a_writable_volume_is_mounted_at_the_techdocs_directory() -> None:
    backstage = values()["backstage"]
    mounts = backstage.get("extraVolumeMounts", [])
    declared = {v["name"] for v in backstage.get("extraVolumes", [])}
    assert any(m["mountPath"] == "/app/techdocs" and m["name"] in declared and not m.get("readOnly") for m in mounts)


@pytest.mark.xfail(
    strict=True,
    reason="platform/apps/backstage/values.yaml (which the README tells people to deploy with) disagrees with the values "
    "Argo CD actually uses: different resources and service block, and it declares a techdocs volume the Application lacks. "
    "Delete it or make the Application read it.",
)
def test_the_standalone_values_file_matches_the_application_values() -> None:
    standalone = yaml.safe_load((REPO_ROOT / "platform/apps/backstage/values.yaml").read_text())
    keys = ("resources", "service", "extraVolumes")
    assert {k: standalone[k] for k in keys} == {k: values().get(k) for k in keys}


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
