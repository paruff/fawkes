"""Generated secrets live in OpenBao and reach the cluster through External Secrets (#2380)."""

import os
import re
import stat
import subprocess
from pathlib import Path

import pytest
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
    ("fawkes", "ghcr-pull"),
}


# Secrets that read another namespace's OpenBao key, so two namespaces hold one value. Grafana's side of Dex's
# grafana client reads the key Dex reads in argocd (#3418), and Backstage's side does the same (#3463).
SHARED = {
    ("monitoring", "grafana-dex-oauth"): "argocd/argocd-grafana-dex",
    ("fawkes", "backstage-dex-oauth"): "argocd/argocd-backstage-dex",
}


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


def test_backstage_and_dex_read_one_client_secret() -> None:
    found = {d["metadata"]["name"]: d for d in docs(APPS / "openbao-secrets" / "externalsecrets.yaml")}
    dex, backstage = found["argocd-backstage-dex"], found["backstage-dex-oauth"]
    assert dex["metadata"]["namespace"] == "argocd"
    # Argo CD resolves $<secret>:<key> in dex.config only from Secrets labelled part-of argocd.
    assert dex["spec"]["target"]["template"]["metadata"]["labels"] == {"app.kubernetes.io/part-of": "argocd"}
    assert backstage["spec"]["data"] == [
        {"secretKey": "clientSecret", "remoteRef": {"key": "argocd/argocd-backstage-dex", "property": "clientSecret"}}
    ]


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
    # The namespace of every ExternalSecret that reads the store, in any manifest here: one left out never syncs.
    users = {
        d["metadata"]["namespace"]
        for path in (APPS / "openbao-secrets").glob("*.yaml")
        for d in docs(path)
        if d["kind"] == "ExternalSecret" and d["spec"]["secretStoreRef"]["name"] == "openbao"
    }
    assert allowed == users | {ns for ns, _ in stored() | BY_HAND}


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


def test_fawkes_pulls_the_private_backstage_image_with_its_own_read_only_secret() -> None:
    """Its own key (#3463): ghcr-push-creds, already in this namespace, can write packages."""
    found = {
        (d["metadata"]["namespace"], d["metadata"]["name"]): d["spec"]
        for d in docs(APPS / "openbao-secrets" / "externalsecrets.yaml")
    }
    spec = found[("fawkes", "ghcr-pull")]
    assert spec["target"]["template"]["type"] == "kubernetes.io/dockerconfigjson"
    assert spec["dataFrom"] == [{"extract": {"key": "fawkes/ghcr-pull"}}]


def test_the_app_applies_only_stores_the_running_openbao_can_serve() -> None:
    """openbao-staging and openbao-prod log in as roles that exist only on an OpenBao started after #3371
    (roles-admin, #2529, is needed to add them to a running one). Applied before then, they stay Degraded
    ("unable to create client") and hold the whole openbao-secrets app Degraded, so they live in
    environment-stores.yaml, outside the kustomization, until the roles exist."""
    base = APPS / "openbao-secrets"
    kustomization = yaml.safe_load((base / "kustomization.yaml").read_text())
    assert kustomization["resources"] == ["clustersecretstore.yaml", "externalsecrets.yaml", "openbao-backup.yaml"]
    assert {d["metadata"]["name"] for d in docs(base / "clustersecretstore.yaml")} == {"openbao"}


def test_every_external_secret_uses_a_store_the_app_applies() -> None:
    base = APPS / "openbao-secrets"
    applied = {d["metadata"]["name"] for d in docs(base / "clustersecretstore.yaml")}
    for d in docs(base / "externalsecrets.yaml"):
        assert d["spec"]["secretStoreRef"]["name"] in applied, d["metadata"]["name"]


# Nightly OpenBao backup (#3486 task 3, D5 option 1): stop OpenBao, tar its data volume to the cluster's container, start it
BACKUP = ROOT / "platform" / "apps" / "openbao-secrets" / "openbao-backup.yaml"
KUSTOMIZATION = ROOT / "platform" / "apps" / "openbao-secrets" / "kustomization.yaml"
OPENBAO_APP = ROOT / "platform" / "apps" / "openbao" / "openbao-application.yaml"


def _docs() -> dict[str, dict]:
    return {f"{d['kind']}/{d['metadata']['name']}": d for d in yaml.safe_load_all(BACKUP.read_text()) if d}


def _cronjob() -> dict:
    return _docs()["CronJob/openbao-backup"]


def _tar_pod() -> dict:
    return yaml.safe_load(_docs()["ConfigMap/openbao-backup-tar-pod"]["data"]["pod.yaml"])


def test_listed_in_the_openbao_secrets_kustomization() -> None:
    assert "openbao-backup.yaml" in yaml.safe_load(KUSTOMIZATION.read_text())["resources"]


def test_nightly_one_at_a_time_and_bounded() -> None:
    cj = _cronjob()["spec"]
    assert cj["schedule"] == "30 1 * * *"
    assert cj["concurrencyPolicy"] == "Forbid"
    assert cj["jobTemplate"]["spec"]["activeDeadlineSeconds"] <= 1800


def test_images_are_pinned_by_digest_and_pods_meet_the_kyverno_rules() -> None:
    pods = [_cronjob()["spec"]["jobTemplate"]["spec"]["template"]["spec"], _tar_pod()["spec"]]
    for pod in pods:
        assert pod["securityContext"]["runAsNonRoot"] is True
        assert pod["securityContext"]["seccompProfile"] == {"type": "RuntimeDefault"}
        for c in pod["containers"]:
            assert "@sha256:" in c["image"]
            assert c["securityContext"]["capabilities"]["drop"] == ["ALL"]
            assert c["securityContext"]["allowPrivilegeEscalation"] is False
            assert {"cpu", "memory"} <= set(c["resources"]["limits"])
            assert {"cpu", "memory"} <= set(c["resources"]["requests"])


def test_tar_pod_mounts_the_data_volume_read_only_as_openbaos_user() -> None:
    spec = _tar_pod()["spec"]
    assert spec["securityContext"]["runAsUser"] == 100
    vol = next(v for v in spec["volumes"] if v["name"] == "data")
    assert vol["persistentVolumeClaim"] == {"claimName": "data-openbao-0", "readOnly": True}
    mount = next(m for m in spec["containers"][0]["volumeMounts"] if m["name"] == "data")
    assert mount["mountPath"] == "/openbao/data" and mount["readOnly"] is True
    assert 'path = "/openbao/data/pebbledb"' in OPENBAO_APP.read_text()


def test_tar_pod_archives_with_a_tool_its_image_has() -> None:
    """The azure-cli image has bsdtar but no tar, so every backup ended in "tar: command not found" (2026-12-25).

    Only pebbledb goes in: an archive of the volume's root can't be restored by a user who doesn't own the target.
    """
    container = _tar_pod()["spec"]["containers"][0]
    assert "/azure-cli:" in container["image"]
    assert container["args"][0].splitlines()[0] == "bsdtar -czf /tmp/openbao.tar.gz -C /openbao/data pebbledb"


def test_rbac_reaches_only_openbaos_statefulset_and_the_objectstore() -> None:
    docs = _docs()
    rules = docs["Role/openbao-backup"]["rules"]
    sts = [r for r in rules if r["resources"][0].startswith("statefulsets")]
    assert all(r["resourceNames"] == ["openbao"] for r in sts)
    assert not any("secrets" in r["resources"] for r in rules)
    store = docs["Role/openbao-backup-objectstore"]["rules"]
    assert store == [
        {
            "apiGroups": ["barmancloud.cnpg.io"],
            "resources": ["objectstores"],
            "resourceNames": ["db-shared-backups"],
            "verbs": ["get"],
        }
    ]


def test_argo_cd_self_heal_leaves_the_replica_count_alone() -> None:
    app = yaml.safe_load(OPENBAO_APP.read_text())
    ignore = app["spec"]["ignoreDifferences"]
    assert {"group": "apps", "kind": "StatefulSet", "name": "openbao", "jsonPointers": ["/spec/replicas"]} in ignore
    assert "RespectIgnoreDifferences=true" in app["spec"]["syncPolicy"]["syncOptions"]


def test_a_killed_backup_runs_again_but_a_failed_one_does_not() -> None:
    """Killed after the scale-down, the shell can't scale OpenBao back up; a second run does, at its end."""
    spec = _cronjob()["spec"]["jobTemplate"]["spec"]
    assert spec["backoffLimit"] == 1
    assert spec["template"]["spec"]["restartPolicy"] == "Never"  # podFailurePolicy needs it
    (rule,) = spec["podFailurePolicy"]["rules"]
    assert rule["action"] == "FailJob"
    # 137 is SIGKILL (out of memory), 143 is SIGTERM (drain, eviction): only those run again.
    assert rule["onExitCodes"] == {"containerName": "backup", "operator": "NotIn", "values": [137, 143]}


FAKE_KUBECTL = """#!/bin/bash
echo "kubectl $*" >> "$LOG"
case "$*" in
  *"get objectstore"*) echo "https://acct.blob.core.windows.net/k3s-lan" ;;
  *"create -f -"*) cat > "$WORK/created.yaml" ;;
  *"wait --for=jsonpath"*) [ "$TAR_FAILS" = 1 ] && exit 1 ; exit 0 ;;
  *"get pod openbao-backup-tar"*)
    [ -n "$TAR_PHASE" ] && { echo "$TAR_PHASE"; exit 0; }
    [ "$TAR_FAILS" = 1 ] && echo Failed || echo Succeeded ;;
esac
exit 0
"""


def _run(tmp_path: Path, tar_fails: bool, phase: str = "", term: bool = False) -> tuple[int, list[str], str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "kubectl"
    fake.write_text(FAKE_KUBECTL)
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    sleep = bin_dir / "sleep"
    kill = "kill -TERM $PPID\n" if term else ""
    sleep.write_text('#!/bin/bash\necho "sleep $*" >> "$LOG"\n' + kill)
    sleep.chmod(sleep.stat().st_mode | stat.S_IEXEC)
    pod_dir = tmp_path / "pod"
    pod_dir.mkdir()
    (pod_dir / "pod.yaml").write_text(_docs()["ConfigMap/openbao-backup-tar-pod"]["data"]["pod.yaml"])
    script = _cronjob()["spec"]["jobTemplate"]["spec"]["template"]["spec"]["containers"][0]["args"][0]
    script = script.replace("/pod/pod.yaml", str(pod_dir / "pod.yaml"))
    log = tmp_path / "log"
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "LOG": str(log), "WORK": str(tmp_path)}
    env["TAR_FAILS"] = "1" if tar_fails else "0"
    env["TAR_PHASE"] = phase
    proc = subprocess.run(
        ["bash", "-euo", "pipefail", "-c", script], env=env, capture_output=True, text=True, check=False
    )
    created = (tmp_path / "created.yaml").read_text() if (tmp_path / "created.yaml").exists() else ""
    return proc.returncode, log.read_text().splitlines(), created


def test_job_stops_openbao_tars_to_the_clusters_container_and_starts_it(tmp_path: Path) -> None:
    code, calls, created = _run(tmp_path, tar_fails=False)
    assert code == 0
    scale_down = calls.index("kubectl -n openbao scale statefulset openbao --replicas=0")
    create = next(i for i, c in enumerate(calls) if c.endswith("create -f -"))
    assert scale_down < create
    assert calls[-1] == "kubectl -n openbao scale statefulset openbao --replicas=1"
    pod = yaml.safe_load(created)
    env = {e["name"]: e["value"] for e in pod["spec"]["containers"][0]["env"]}
    assert env["CONTAINER"] == "k3s-lan"
    assert env["STAMP"].endswith("Z") and "__" not in env["STAMP"]


@pytest.mark.parametrize("tar_fails", [True])
def test_openbao_starts_again_when_the_tar_fails(tmp_path: Path, tar_fails: bool) -> None:
    code, calls, _ = _run(tmp_path, tar_fails=tar_fails)
    assert code != 0
    assert calls[-1] == "kubectl -n openbao scale statefulset openbao --replicas=1"


def test_a_failed_tar_pod_ends_the_job_at_once_not_after_the_timeout(tmp_path: Path) -> None:
    """A tar pod that fails must not keep OpenBao stopped for the whole wait (KubeJobFailed, 2026-12-25)."""
    code, calls, _ = _run(tmp_path, tar_fails=True)
    assert code != 0
    assert not any("wait --for=jsonpath" in c for c in calls), "waiting only for Succeeded misses a Failed pod"
    assert sum(c.startswith("sleep") for c in calls) == 0
    assert any(c.startswith("kubectl -n openbao logs openbao-backup-tar") for c in calls)
    assert calls[-1] == "kubectl -n openbao scale statefulset openbao --replicas=1"


SCALE_UP = "kubectl -n openbao scale statefulset openbao --replicas=1"


def _assert_volume_freed_then_openbao_started(calls: list[str]) -> None:
    assert calls[-1] == SCALE_UP
    assert calls[-2].startswith("kubectl -n openbao delete pod openbao-backup-tar") and "--wait=false" not in calls[-2]


@pytest.mark.parametrize("phase", ["Pending", "Running"])
def test_a_stuck_tar_pod_is_deleted_before_openbao_starts(tmp_path: Path, phase: str) -> None:
    """It holds the single-node data volume: openbao-0 can't start on another node until it is gone."""
    code, calls, _ = _run(tmp_path, tar_fails=False, phase=phase)
    assert code != 0
    _assert_volume_freed_then_openbao_started(calls)


def test_openbao_starts_again_when_the_job_is_asked_to_stop(tmp_path: Path) -> None:
    code, calls, _ = _run(tmp_path, tar_fails=False, phase="Running", term=True)
    assert code == 143
    assert sum(c.startswith("sleep") for c in calls) == 1, "it stops at once, not after the wait"
    _assert_volume_freed_then_openbao_started(calls)
