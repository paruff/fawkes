"""SCORE-to-Kubernetes behaviour: what a developer's score.yaml turns into, per environment.

Replaces tests/bdd/features/score-integration.feature (14 scenarios) and score_steps.py. Where a claimed behaviour is not
implemented by charts/score-transformer/generator.py it is pinned with a strict xfail so the implementation turns it green.
"""

import importlib.util
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
_path = REPO_ROOT / "charts/score-transformer/generator.py"
_spec = importlib.util.spec_from_file_location("score_generator_scenarios", _path)
assert _spec is not None and _spec.loader is not None, f"cannot load {_path}"
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
ScoreGenerator = _mod.ScoreGenerator

TEMPLATE_SCORE = REPO_ROOT / "templates/golden-path-service/score.yaml"


def spec(**overrides) -> dict:
    base = {
        "apiVersion": "score.dev/v1b1",
        "metadata": {"name": "my-service"},
        "containers": {
            "web": {
                "image": "ghcr.io/team/my-service:1.0.0",
                "resources": {
                    "limits": {"memory": "256Mi", "cpu": "500m"},
                    "requests": {"memory": "128Mi", "cpu": "250m"},
                },
            }
        },
        "service": {"ports": {"http": {"port": 80, "targetPort": 8080, "protocol": "tcp"}}},
        "route": {"host": "my-service.${ENVIRONMENT}.fawkes.idp"},
    }
    return {**base, **overrides}


def generate(tmp_path: Path, score: dict, env: str = "staging") -> dict[str, list[dict]]:
    """Run the real generator over a score.yaml and return every generated manifest by file name."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    source = tmp_path / "score.yaml"
    source.write_text(yaml.safe_dump(score))
    out = tmp_path / "out"
    generator = ScoreGenerator(str(source), env, str(out))
    generator.load_score()
    generator.generate_all()
    return {f.name: list(yaml.safe_load_all(f.read_text())) for f in sorted(out.glob("*.yaml"))}


def container(manifests: dict) -> dict:
    return manifests["deployment.yaml"][0]["spec"]["template"]["spec"]["containers"][0]


# --- the golden-path template -----------------------------------------------------------------------------


def test_golden_path_template_ships_a_score_file_with_workload_and_resources() -> None:
    score = yaml.safe_load(TEMPLATE_SCORE.read_text())
    assert {"apiVersion", "metadata", "containers", "resources"} <= score.keys()


def test_golden_path_template_generates_deployment_service_and_ingress(tmp_path: Path) -> None:
    files = generate(tmp_path, yaml.safe_load(TEMPLATE_SCORE.read_text()), "staging")
    assert {"deployment.yaml", "service.yaml", "ingress.yaml"} <= files.keys()


def test_no_environment_placeholder_survives_in_any_generated_manifest(tmp_path: Path) -> None:
    files = generate(tmp_path, yaml.safe_load(TEMPLATE_SCORE.read_text()), "staging")
    assert [name for name, docs in files.items() if "${ENVIRONMENT}" in yaml.safe_dump(docs)] == []


# --- translation ------------------------------------------------------------------------------------------


def test_deployment_service_and_ingress_are_generated_and_traceable_to_score(tmp_path: Path) -> None:
    files = generate(tmp_path, spec())
    assert {"deployment.yaml", "service.yaml", "ingress.yaml"} == set(files)
    assert files["deployment.yaml"][0]["metadata"]["annotations"]["score.dev/source"] == "score.yaml"


@pytest.mark.parametrize("memory", ["256Mi", "512Mi"])
def test_changing_a_score_limit_changes_the_deployment_without_touching_kubernetes_yaml(
    tmp_path: Path, memory: str
) -> None:
    score = spec()
    score["containers"]["web"]["resources"]["limits"]["memory"] = memory
    assert container(generate(tmp_path, score))["resources"]["limits"]["memory"] == memory


@pytest.mark.parametrize(
    ("env", "host"),
    [
        ("staging", "my-service.staging.fawkes.idp"),
        ("prod", "my-service.prod.fawkes.idp"),
    ],
)
def test_the_same_score_file_deploys_to_each_environment_with_its_own_host_and_namespace(
    tmp_path: Path, env: str, host: str
) -> None:
    # The golden paths deploy every service to the `staging` and `prod` namespaces (golden-paths-applicationset.yaml).
    files = generate(tmp_path, spec(extensions={"fawkes": {"team": "team-a"}}), env)
    assert files["ingress.yaml"][0]["spec"]["rules"][0]["host"] == host
    assert files["deployment.yaml"][0]["metadata"]["namespace"] == env


def test_an_environment_without_a_golden_path_namespace_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="staging, prod"):
        generate(tmp_path, spec(), "dev")


# --- resources --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", ["postgres", "redis", "secret"])
def test_credential_resources_get_an_external_secret(tmp_path: Path, kind: str) -> None:
    files = generate(tmp_path, spec(resources={"db": {"type": kind}}))
    (secret,) = files["externalsecret-db.yaml"]
    assert secret["kind"] == "ExternalSecret"
    assert secret["spec"]["target"]["name"] == "my-service-db-credentials"


def test_a_postgres_resource_reaches_the_container_as_database_url(tmp_path: Path) -> None:
    files = generate(tmp_path, spec(resources={"db": {"type": "postgres"}}))
    assert "DATABASE_URL" in {e["name"] for e in container(files).get("env", [])}


def secret_ref(env: list[dict], name: str) -> dict:
    (entry,) = [e for e in env if e["name"] == name]
    return entry["valueFrom"]["secretKeyRef"]


@pytest.mark.parametrize(("kind", "variable"), [("postgres", "DATABASE_URL"), ("redis", "REDIS_URL")])
def test_a_connection_resource_reads_uri_from_openbao_into_its_default_variable(
    tmp_path: Path, kind: str, variable: str
) -> None:
    files = generate(tmp_path, spec(resources={"db": {"type": kind}}))
    (secret,) = files["externalsecret-db.yaml"]
    # Each environment's store reads only its own part of OpenBao (environment-stores.yaml).
    assert secret["spec"]["secretStoreRef"] == {"kind": "ClusterSecretStore", "name": "openbao-staging"}
    assert secret["spec"]["data"] == [
        {"secretKey": "uri", "remoteRef": {"key": "staging/my-service-db", "property": "uri"}}
    ]
    assert secret_ref(container(files)["env"], variable) == {"name": "my-service-db-credentials", "key": "uri"}


def test_a_variable_that_names_a_connection_string_reads_it_under_its_own_name(tmp_path: Path) -> None:
    score = spec(resources={"main": {"type": "postgres"}})
    score["containers"]["web"]["variables"] = {"PRIMARY_DB": "${resources.main.connection_string}", "LOG_LEVEL": "info"}
    env = container(generate(tmp_path, score))["env"]
    assert secret_ref(env, "PRIMARY_DB") == {"name": "my-service-main-credentials", "key": "uri"}
    assert {"name": "LOG_LEVEL", "value": "info"} in env
    assert "DATABASE_URL" not in {e["name"] for e in env}


def test_a_secret_resource_maps_each_key_from_its_openbao_path(tmp_path: Path) -> None:
    api = {
        "type": "secret",
        "metadata": {"annotations": {"fawkes.dev/vault-path": "${ENVIRONMENT}/my-service-api-keys"}},
        "properties": {"keys": ["API_KEY", "JWT_SECRET"]},
    }
    score = spec(resources={"api": api})
    score["containers"]["web"]["variables"] = {"TOKEN": "${resources.api.API_KEY}"}
    files = generate(tmp_path, score)
    (secret,) = files["externalsecret-api.yaml"]
    assert secret["spec"]["data"] == [
        {"secretKey": k, "remoteRef": {"key": "staging/my-service-api-keys", "property": k}}
        for k in ("API_KEY", "JWT_SECRET")
    ]
    assert secret_ref(container(files)["env"], "TOKEN") == {"name": "my-service-api-credentials", "key": "API_KEY"}


def test_a_secret_without_a_path_reads_where_a_login_would(tmp_path: Path) -> None:
    (secret,) = generate(tmp_path, spec(resources={"api": {"type": "secret", "properties": {"keys": ["K"]}}}))[
        "externalsecret-api.yaml"
    ]
    assert secret["spec"]["data"] == [
        {"secretKey": "K", "remoteRef": {"key": "staging/my-service-api", "property": "K"}}
    ]


@pytest.mark.parametrize("path", ["prod/my-service-api-keys", "my-team/my-service-api-keys"])
def test_a_secret_path_outside_the_environment_its_store_reads_is_refused(tmp_path: Path, path: str) -> None:
    api = {
        "type": "secret",
        "metadata": {"annotations": {"fawkes.dev/vault-path": path}},
        "properties": {"keys": ["K"]},
    }
    with pytest.raises(ValueError, match="staging/"):
        generate(tmp_path, spec(resources={"api": api}))


def test_an_unreferenced_secret_resource_gives_one_variable_per_key(tmp_path: Path) -> None:
    api = {"type": "secret", "properties": {"keys": ["API_KEY", "JWT_SECRET"]}}
    env = container(generate(tmp_path, spec(resources={"api": api})))["env"]
    for key in ("API_KEY", "JWT_SECRET"):
        assert secret_ref(env, key) == {"name": "my-service-api-credentials", "key": key}


def test_a_volume_resource_becomes_a_pvc_of_the_requested_size(tmp_path: Path) -> None:
    files = generate(tmp_path, spec(resources={"data": {"type": "volume", "properties": {"size": "5Gi"}}}))
    (pvc,) = files["pvc-data.yaml"]
    assert pvc["kind"] == "PersistentVolumeClaim"
    assert pvc["spec"]["resources"]["requests"]["storage"] == "5Gi"
    assert pvc["spec"]["accessModes"] == ["ReadWriteOnce"]


def test_a_volume_without_a_size_defaults_to_1gi(tmp_path: Path) -> None:
    (pvc,) = generate(tmp_path, spec(resources={"data": {"type": "volume"}}))["pvc-data.yaml"]
    assert pvc["spec"]["resources"]["requests"]["storage"] == "1Gi"


def test_a_volume_resource_is_mounted_in_the_deployment(tmp_path: Path) -> None:
    files = generate(tmp_path, spec(resources={"data": {"type": "volume"}}))
    assert container(files).get("volumeMounts")


@pytest.mark.parametrize(
    ("properties", "mount_path"), [({"mountPath": "/app/uploads"}, "/app/uploads"), ({}, "/data/uploads")]
)
def test_a_volume_mounts_its_pvc_at_the_mount_path_else_under_data(
    tmp_path: Path, properties: dict, mount_path: str
) -> None:
    files = generate(tmp_path, spec(resources={"uploads": {"type": "volume", "properties": properties}}))
    (pvc,) = files["pvc-uploads.yaml"]
    pod = files["deployment.yaml"][0]["spec"]["template"]["spec"]
    assert pod["volumes"] == [{"name": "uploads", "persistentVolumeClaim": {"claimName": pvc["metadata"]["name"]}}]
    assert container(files)["volumeMounts"] == [{"name": "uploads", "mountPath": mount_path}]


# --- extensions -------------------------------------------------------------------------------------------


def test_autoscaling_extension_generates_an_hpa_for_the_deployment(tmp_path: Path) -> None:
    score = spec(extensions={"fawkes": {"autoscaling": {"enabled": True, "minReplicas": 2, "maxReplicas": 10}}})
    files = generate(tmp_path, score)
    (hpa,) = files["hpa.yaml"]
    assert (hpa["spec"]["minReplicas"], hpa["spec"]["maxReplicas"]) == (2, 10)
    assert hpa["spec"]["scaleTargetRef"]["name"] == "my-service"


def test_the_documented_deployment_autoscaling_block_sets_cpu_and_memory_targets(tmp_path: Path) -> None:
    autoscaling = {"enabled": True, "maxReplicas": 20, "targetMemoryUtilizationPercentage": 80}
    files = generate(tmp_path, spec(extensions={"fawkes": {"deployment": {"autoscaling": autoscaling}}}))
    (hpa,) = files["hpa.yaml"]
    assert hpa["apiVersion"] == "autoscaling/v2"
    assert hpa["metadata"]["namespace"] == "staging"
    assert (hpa["spec"]["minReplicas"], hpa["spec"]["maxReplicas"]) == (2, 20)
    targets = {m["resource"]["name"]: m["resource"]["target"]["averageUtilization"] for m in hpa["spec"]["metrics"]}
    assert targets == {"cpu": 70, "memory": 80}


def test_disabled_autoscaling_generates_no_hpa(tmp_path: Path) -> None:
    files = generate(tmp_path, spec(extensions={"fawkes": {"autoscaling": {"enabled": False, "maxReplicas": 5}}}))
    assert "hpa.yaml" not in files


def test_metrics_extension_adds_prometheus_annotations(tmp_path: Path) -> None:
    score = spec(extensions={"fawkes": {"observability": {"metrics": {"enabled": True, "port": 9090}}}})
    annotations = generate(tmp_path, score)["deployment.yaml"][0]["spec"]["template"]["metadata"]["annotations"]
    assert annotations["prometheus.io/scrape"] == "true"
    assert annotations["prometheus.io/port"] == "9090"
    assert annotations["prometheus.io/path"] == "/metrics"


def test_security_extension_sets_the_pod_security_context(tmp_path: Path) -> None:
    score = spec(extensions={"fawkes": {"security": {"runAsNonRoot": True, "runAsUser": 65534}}})
    pod = generate(tmp_path, score)["deployment.yaml"][0]["spec"]["template"]["spec"]
    assert pod["securityContext"]["runAsNonRoot"] is True
    assert pod["securityContext"]["runAsUser"] == 65534


def test_every_container_is_locked_down_whatever_the_score_file_says(tmp_path: Path) -> None:
    sc = container(generate(tmp_path, spec()))["securityContext"]
    assert sc["allowPrivilegeEscalation"] is False and sc["readOnlyRootFilesystem"] is True
    assert sc["runAsNonRoot"] is True and sc["capabilities"]["drop"] == ["ALL"]


def test_replicas_come_from_the_deployment_extension_else_two(tmp_path: Path) -> None:
    assert generate(tmp_path, spec())["deployment.yaml"][0]["spec"]["replicas"] == 2
    score = spec(extensions={"fawkes": {"deployment": {"replicas": 5}}})
    assert generate(tmp_path / "b", score)["deployment.yaml"][0]["spec"]["replicas"] == 5
