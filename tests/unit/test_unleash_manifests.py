"""Unleash (feature flags) manifests are internally consistent and match the database and secrets they depend on.

Replaces the static scenarios of tests/bdd/features/feature-flags-unleash.feature, whose steps mostly checked that
words such as "openfeature" appeared in the ADR. Unleash is deferred (platform/apps-deferred), so nothing is live;
the cluster scenarios (rollout percentages, restart persistence, OpenFeature SDK against a running server) belong in
`make test-live` once it is activated.
"""

from functools import cache
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFERRED = REPO_ROOT / "platform/apps-deferred"


@cache
def docs() -> dict[str, dict]:
    loaded = yaml.safe_load_all((DEFERRED / "unleash/deployment.yaml").read_text())
    return {f"{d['kind']}/{d['metadata']['name']}": d for d in loaded if d}


def pod() -> dict:
    return docs()["Deployment/unleash"]["spec"]["template"]["spec"]


def server() -> dict:
    return next(c for c in pod()["containers"] if c["name"] == "unleash")


def test_expected_resources_are_present() -> None:
    assert {
        "ConfigMap/unleash-config",
        "Deployment/unleash",
        "Service/unleash",
        "Ingress/unleash",
        "ServiceMonitor/unleash",
    } <= docs().keys()


def test_two_replicas_and_the_server_image_is_pinned() -> None:
    assert docs()["Deployment/unleash"]["spec"]["replicas"] == 2
    assert server()["image"].split(":")[1] not in {"latest", ""}


def test_application_deploys_after_the_database_from_the_path_it_will_have_once_activated() -> None:
    app = yaml.safe_load((DEFERRED / "unleash-application.yaml").read_text())
    assert int(app["metadata"]["annotations"]["argocd.argoproj.io/sync-wave"]) > 0
    assert app["spec"]["source"]["path"] == "platform/apps/unleash"  # deferred apps keep their post-activation path
    assert app["spec"]["syncPolicy"]["automated"]["selfHeal"] is True


def test_database_host_is_the_shared_postgres_cluster_read_write_service() -> None:
    cluster = next(
        d
        for d in yaml.safe_load_all((REPO_ROOT / "platform/apps/postgresql/db-shared-dev-cluster.yaml").read_text())
        if d and d["kind"] == "Cluster"
    )
    host = docs()["ConfigMap/unleash-config"]["data"]["DATABASE_HOST"]
    assert host.startswith(f"{cluster['metadata']['name']}-rw.")


def test_the_cluster_creates_the_unleash_database_and_role_the_config_names() -> None:
    cluster = (REPO_ROOT / "platform/apps/postgresql/db-shared-dev-cluster.yaml").read_text()
    assert docs()["ConfigMap/unleash-config"]["data"]["DATABASE_NAME"] == "unleash"
    assert "CREATE DATABASE unleash OWNER unleash_user" in cluster


def test_database_credentials_come_from_the_secret_the_platform_provisions() -> None:
    refs = {e["valueFrom"]["secretKeyRef"]["name"] for e in server()["env"] if "secretKeyRef" in e.get("valueFrom", {})}
    assert refs == {"db-unleash-credentials"}
    assert (REPO_ROOT / "platform/apps/postgresql/secrets/db-unleash-credentials-sealed.yaml").exists()
    assert "db-unleash-credentials" in (REPO_ROOT / "scripts/store-secrets.sh").read_text()


def test_no_placeholder_credentials_are_committed() -> None:
    """unleash-secret comes from OpenBao through an ExternalSecret, not from Git (#2717)."""
    assert "Secret/unleash-secret" not in docs()
    assert "changeme" not in (DEFERRED / "unleash/deployment.yaml").read_text()
    external = [
        d
        for d in yaml.safe_load_all((REPO_ROOT / "platform/apps/openbao-secrets/externalsecrets.yaml").read_text())
        if d and d["kind"] == "ExternalSecret" and d["metadata"]["name"] == "unleash-secret"
    ]
    assert len(external) == 1
    spec = external[0]["spec"]
    assert spec["secretStoreRef"] == {"kind": "ClusterSecretStore", "name": "openbao"}
    assert spec["dataFrom"] == [{"extract": {"key": "fawkes/unleash-secret"}}]
    assert external[0]["metadata"]["namespace"] == "fawkes"


def test_pod_runs_non_root_with_a_read_only_root_and_resource_limits() -> None:
    assert pod()["securityContext"]["runAsNonRoot"] is True
    assert server()["securityContext"]["readOnlyRootFilesystem"] is True
    assert {"requests", "limits"} <= server()["resources"].keys()


def test_probes_use_the_health_endpoint_on_the_server_port() -> None:
    for probe in ("livenessProbe", "readinessProbe"):
        assert server()[probe]["httpGet"]["path"] == "/health"


def test_service_and_ingress_route_to_the_server_port_over_tls() -> None:
    port = docs()["Service/unleash"]["spec"]["ports"][0]
    assert port["port"] == 4242 and port["name"] == "http"
    ingress = docs()["Ingress/unleash"]["spec"]
    assert ingress["tls"][0]["hosts"] == [ingress["rules"][0]["host"]] == ["unleash.fawkes.idp"]
    backend = ingress["rules"][0]["http"]["paths"][0]["backend"]["service"]
    assert (backend["name"], backend["port"]["number"]) == ("unleash", 4242)


def test_prometheus_metrics_are_enabled_and_scraped_on_the_path_unleash_serves() -> None:
    path = "/internal-backstage/prometheus"
    assert docs()["ConfigMap/unleash-config"]["data"]["ENABLE_PROMETHEUS_METRICS"] == "true"
    endpoint = docs()["ServiceMonitor/unleash"]["spec"]["endpoints"][0]
    assert endpoint["path"] == path and endpoint["port"] == docs()["Service/unleash"]["spec"]["ports"][0]["name"]
    assert docs()["Deployment/unleash"]["spec"]["template"]["metadata"]["annotations"]["prometheus.io/path"] == path


def test_service_monitor_selects_the_service() -> None:
    labels = docs()["Service/unleash"]["metadata"]["labels"]
    assert docs()["ServiceMonitor/unleash"]["spec"]["selector"]["matchLabels"].items() <= labels.items()


def test_docs_and_validator_use_the_openbao_secrets() -> None:
    """#2717: both Secrets come from OpenBao through External Secrets, so nothing tells you to create them by hand."""
    readme = (DEFERRED / "unleash/README.md").read_text()
    validator = (DEFERRED / "unleash/validate-unleash.sh").read_text()
    assert "kubectl create secret" not in readme
    assert "scripts/store-secrets.sh" in readme
    assert "--for=condition=Ready externalsecret" in validator
    assert "unleash-secret db-unleash-credentials" in validator
