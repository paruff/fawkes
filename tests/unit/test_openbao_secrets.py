"""Generated secrets live in OpenBao and reach the cluster through External Secrets (#2380)."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APPS = ROOT / "platform" / "apps"


# Values only a person can supply; docs/MULTI_PROVIDER_SETUP.md says how to put each one.
BY_HAND = {
    ("fawkes", "ghcr-push-creds"),
    ("kyverno", "ghcr-pull-creds"),
    ("fawkes", "sonarqube-scan-token"),
    ("fawkes", "tekton-gitops-github-token"),
    ("fawkes", "cosign-signing-key"),
    ("fawkes", "dora-metrics-github-token"),
    ("fawkes", "backstage-plane-token"),
    ("fawkes", "backstage-scaffolder-token"),
    ("fawkes", "backstage-github-credentials"),
    ("monitoring", "alertmanager-slack-webhook"),
    ("fawkes", "db-shared-backups"),
    ("argocd", "argocd-github-oauth"),
    ("monitoring", "grafana-github-oauth"),
    ("fawkes", "backstage-github-oauth"),
    ("staging", "ghcr-pull"),
    ("prod", "ghcr-pull"),
}


# Secrets that read another namespace's OpenBao key, so two namespaces hold one value. Grafana's side of Dex's
# grafana client reads the key Dex reads in argocd (#3418).
SHARED = {("monitoring", "grafana-dex-oauth"): "argocd/argocd-grafana-dex"}


def stored() -> set[tuple[str, str]]:
    script = (ROOT / "scripts" / "store-secrets.sh").read_text()
    return set(re.findall(r"^store (\S+) (\S+) ", script, re.MULTILINE))


def docs(path: Path) -> list[dict]:
    return [d for d in yaml.safe_load_all(path.read_text()) if d]


def test_every_stored_secret_has_an_external_secret() -> None:
    found = {
        (d["metadata"]["namespace"], d["metadata"]["name"]): d["spec"]
        for d in docs(APPS / "openbao-secrets" / "externalsecrets.yaml")
    }
    assert set(found) == stored() | BY_HAND | set(SHARED)
    for (namespace, name), spec in found.items():
        assert spec["target"]["name"] == name
        if (namespace, name) in SHARED:
            key = SHARED[(namespace, name)]
            assert {d["remoteRef"]["key"] for d in spec["data"]} == {key}
            assert tuple(key.split("/")) in stored()
            continue
        assert spec["dataFrom"] == [{"extract": {"key": f"{namespace}/{name}"}}]


def test_external_secrets_logs_in_as_the_account_openbao_trusts() -> None:
    bao = (APPS / "openbao" / "openbao-application.yaml").read_text()
    assert 'bound_service_account_names = ["external-secrets"]' in bao
    assert 'bound_service_account_namespaces = ["external-secrets"]' in bao
    eso = docs(APPS / "external-secrets" / "external-secrets-operator-application.yaml")[0]
    assert eso["spec"]["destination"]["namespace"] == "external-secrets"
    assert yaml.safe_load(eso["spec"]["source"]["helm"]["values"])["serviceAccount"]["name"] == "external-secrets"
    auth = docs(APPS / "openbao-secrets" / "clustersecretstore.yaml")[0]["spec"]["provider"]["vault"]["auth"]
    assert auth["kubernetes"]["role"] == "external-secrets"
    assert auth["kubernetes"]["serviceAccountRef"] == {"name": "external-secrets", "namespace": "external-secrets"}


def test_both_apps_are_deployed() -> None:
    bootstrap = ROOT / "platform" / "bootstrap"
    assert "external-secrets-operator-application.yaml" in (bootstrap / "platform-applicationset.yaml").read_text()
    assert "openbao-secrets-application.yaml" in (bootstrap / "path-based-applications.yaml").read_text()


def test_ignite_stores_secrets_after_argo_cd_starts_openbao() -> None:
    ignite = (ROOT / "scripts" / "ignite.sh").read_text()
    assert ignite.index('"seed_applications"') < ignite.index("store-secrets.sh")


def test_only_the_platform_namespaces_may_use_the_store() -> None:
    store = docs(APPS / "openbao-secrets" / "clustersecretstore.yaml")[0]
    allowed = {ns for c in store["spec"]["conditions"] for ns in c["namespaces"]}
    assert allowed == {ns for ns, _ in stored() | BY_HAND}


def test_every_hand_provided_secret_is_documented() -> None:
    setup = (ROOT / "docs" / "MULTI_PROVIDER_SETUP.md").read_text()
    for namespace, name in BY_HAND:
        assert f"put-secret.sh {namespace} {name} " in setup, name


# Staging and prod pull private golden-path images with a ghcr-pull Secret (#2601). Each environment
# gets its own store and OpenBao role that reads only that environment's path, not all of secret/.
ENVIRONMENTS = ("staging", "prod")


def test_each_environment_has_a_store_limited_to_its_namespace() -> None:
    stores = {d["metadata"]["name"]: d["spec"] for d in docs(APPS / "openbao-secrets" / "environment-stores.yaml")}
    for env in ENVIRONMENTS:
        spec = stores[f"openbao-{env}"]
        assert spec["conditions"] == [{"namespaces": [env]}]
        auth = spec["provider"]["vault"]["auth"]["kubernetes"]
        assert auth["role"] == f"external-secrets-{env}"
        assert auth["serviceAccountRef"] == {"name": "external-secrets", "namespace": "external-secrets"}


def test_openbao_creates_a_role_per_environment_that_reads_only_its_path() -> None:
    bao = (APPS / "openbao" / "openbao-application.yaml").read_text()
    for env in ENVIRONMENTS:
        assert f'path = "sys/policies/acl/external-secrets-{env}"' in bao
        assert f'path \\"secret/data/{env}/*\\" {{ capabilities = [\\"read\\"] }}' in bao
        role = bao[bao.index(f'path = "auth/kubernetes/role/external-secrets-{env}"') :]
        role = role[: role.index("}")]
        assert f'token_policies = ["external-secrets-{env}"]' in role
        assert 'bound_service_account_names = ["external-secrets"]' in role


def test_each_environment_gets_a_ghcr_pull_secret_for_private_images() -> None:
    found = {
        (d["metadata"]["namespace"], d["metadata"]["name"]): d["spec"]
        for d in docs(APPS / "openbao-secrets" / "externalsecrets.yaml")
    }
    for env in ENVIRONMENTS:
        spec = found[(env, "ghcr-pull")]
        assert spec["target"]["template"]["type"] == "kubernetes.io/dockerconfigjson"
        # Stopgap the owner chose (#2601 option B): the shared store until the running OpenBao has the
        # per-environment roles; then this becomes openbao-<env> and the shared store drops the namespace.
        assert spec["secretStoreRef"] == {"kind": "ClusterSecretStore", "name": "openbao"}


def test_the_app_applies_only_stores_the_running_openbao_can_serve() -> None:
    """openbao-staging and openbao-prod log in as roles that exist only on an OpenBao started after #3371
    (roles-admin, #2529, is needed to add them to a running one). Applied before then, they stay Degraded
    ("unable to create client") and hold the whole openbao-secrets app Degraded, so they live in
    environment-stores.yaml, outside the kustomization, until the roles exist."""
    base = APPS / "openbao-secrets"
    kustomization = yaml.safe_load((base / "kustomization.yaml").read_text())
    assert kustomization["resources"] == ["clustersecretstore.yaml", "externalsecrets.yaml"]
    assert {d["metadata"]["name"] for d in docs(base / "clustersecretstore.yaml")} == {"openbao"}


def test_every_external_secret_uses_a_store_the_app_applies() -> None:
    base = APPS / "openbao-secrets"
    applied = {d["metadata"]["name"] for d in docs(base / "clustersecretstore.yaml")}
    for d in docs(base / "externalsecrets.yaml"):
        assert d["spec"]["secretStoreRef"]["name"] in applied, d["metadata"]["name"]
