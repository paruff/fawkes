"""A signed push to main of the example service starts the real pipeline (#1804)."""

import ipaddress
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

TEKTON = Path(__file__).resolve().parents[2] / "platform/apps/tekton"
PIPELINE_NAME = "python-fawkes-path-pipeline"  # `<service>-pipeline` feeds per-service lead time


def docs(name: str) -> dict[str, dict]:
    return {d["kind"]: d for d in yaml.safe_load_all((TEKTON / name).read_text()) if d}


def listener_docs(kind: str) -> list[dict]:
    """Every document of a kind (docs() keeps only the last of each kind)."""
    return [
        d
        for d in yaml.safe_load_all((TEKTON / "eventlistener-github-skeleton.yaml").read_text())
        if d and d["kind"] == kind
    ]


def test_trigger_starts_the_golden_path_pipeline() -> None:
    assert docs("golden-path-pipeline.yaml")["Pipeline"]["metadata"]["name"] == PIPELINE_NAME
    templates = listener_docs("TriggerTemplate")
    assert len(templates) == 3  # Python, Java and scaffolded services
    for template in templates:
        (run,) = template["spec"]["resourcetemplates"]
        assert run["kind"] == "PipelineRun"
        assert run["spec"]["pipelineRef"]["name"] == PIPELINE_NAME
        assert {w["name"] for w in run["spec"]["workspaces"]} == {"source", "dockerconfig"}


def test_only_signed_pushes_to_main_of_one_repo_are_accepted() -> None:
    triggers = docs("eventlistener-github-skeleton.yaml")["EventListener"]["spec"]["triggers"]
    repos = []
    for trigger in triggers:
        interceptors = {i["ref"]["name"]: {p["name"]: p["value"] for p in i["params"]} for i in trigger["interceptors"]}
        assert interceptors["github"]["secretRef"]["secretName"] == "github-webhook-secret"
        assert "refs/heads/main" in interceptors["cel"]["filter"]
        match = re.search(r"full_name == '([^']+)'", interceptors["cel"]["filter"])
        if match:
            repos.append(match[1])
        else:  # the scaffolded-service rule: one owner, one name suffix (#2354)
            assert "^paruff/" in interceptors["cel"]["filter"] and "-fawkes-path$" in interceptors["cel"]["filter"]
    assert repos == ["paruff/python-fawkes-path", "paruff/java-fawkes-path"]


def test_build_targets_one_platform() -> None:
    # kaniko's --customPlatform takes a single platform; a comma list fails the build.
    text = (TEKTON / "golden-path-pipeline.yaml").read_text()
    assert "--customPlatform=linux/amd64,linux/arm64" not in text


def test_webhook_ingress_does_not_depend_on_a_hostname() -> None:
    # The AKS public IP changes on every rebuild. This is the route on the bare IP; the TLS route has a
    # host on purpose (#3055, see test_webhook_tls_ingress.py), and docs() would return only the last Ingress.
    ingress = next(i for i in listener_docs("Ingress") if i["metadata"]["name"] == "github-push-listener")
    (rule,) = ingress["spec"]["rules"]
    assert "host" not in rule
    assert rule["http"]["paths"][0]["path"] == "/tekton-webhook"


def test_the_pushed_commit_is_what_gets_built() -> None:
    for template in listener_docs("TriggerTemplate"):
        (run,) = template["spec"]["resourcetemplates"]
        assert {"name": "revision", "value": "$(tt.params.git-revision)"} in run["spec"]["params"]
    # `git clone --branch` rejects a commit SHA; fetch accepts a branch or a SHA.
    clone = docs("golden-path-pipeline.yaml")["Pipeline"]["spec"]["tasks"][0]["taskSpec"]["steps"][0]["script"]
    assert "--branch" not in clone
    assert 'fetch --depth 1 origin "$(params.revision)"' in clone


def test_interceptor_refs_name_their_kind() -> None:
    # Without `kind` the listener resolves an empty URL: `Post "": unsupported protocol scheme`.
    for trigger in docs("eventlistener-github-skeleton.yaml")["EventListener"]["spec"]["triggers"]:
        assert [i["ref"].get("kind") for i in trigger["interceptors"]] == ["ClusterInterceptor"] * 2


def test_cluster_interceptors_point_at_the_install_namespace() -> None:
    patches = yaml.safe_load((TEKTON / "kustomization.yaml").read_text())["patches"]
    (patch,) = [p for p in patches if p.get("target", {}).get("kind") == "ClusterInterceptor"]
    assert yaml.safe_load(patch["patch"]) == [
        {"op": "replace", "path": "/spec/clientConfig/service/namespace", "value": "fawkes"}
    ]


def test_no_standalone_volume_claim_can_hang_the_sync() -> None:
    # Nothing consumed it, so it stayed Pending and Argo CD never finished syncing.
    manifests = yaml.safe_load_all((TEKTON / "golden-path-pipeline.yaml").read_text())
    assert "PersistentVolumeClaim" not in {d["kind"] for d in manifests if d}


def test_listener_cannot_read_secrets() -> None:
    # The listener is internet-facing; only the core interceptors need the webhook Secret.
    manifests = yaml.safe_load_all((TEKTON / "eventlistener-github-skeleton.yaml").read_text())
    rules = [r for d in manifests if d and d["kind"] in ("Role", "ClusterRole") for r in d["rules"]]
    assert not [r for r in rules if {"secrets", "*"} & set(r["resources"])]


def test_webhook_is_rate_limited_and_only_open_to_github() -> None:
    ingresses = listener_docs("Ingress")
    assert len(ingresses) >= 1
    for ingress in ingresses:  # every route to the listener, the IP one and the TLS one
        annotations = ingress["metadata"]["annotations"]
        prefix = "nginx.ingress.kubernetes.io/"
        for name in ("limit-rpm", "limit-connections", "proxy-body-size"):
            assert annotations[prefix + name], ingress["metadata"]["name"]
        ranges = [ipaddress.ip_network(c) for c in annotations[prefix + "whitelist-source-range"].split(",")]
        assert ranges and all(r.prefixlen >= 20 for r in ranges), ingress["metadata"]["name"]


def test_ingress_does_not_trust_a_client_supplied_source_address() -> None:
    # With forwarded headers trusted, any caller can forge X-Forwarded-For past the allowlist.
    path = TEKTON.parent / "ingress-nginx/ingress-nginx-application.yaml"
    controller = yaml.safe_load(path.read_text())["spec"]["source"]["helm"]["valuesObject"]["controller"]
    assert controller["config"]["use-forwarded-headers"] == "false"
    assert controller["service"]["externalTrafficPolicy"] == "Local"
    azure = yaml.safe_load((path.parent / "values-azure.yaml").read_text())["controller"]["config"]
    # enable-real-ip alone also reads X-Forwarded-For.
    assert azure["use-forwarded-headers"] == "false"
    assert "enable-real-ip" not in azure


def test_listener_account_can_only_start_the_golden_path() -> None:
    # `create pipelineruns` alone is enough to mount any Secret in the namespace.
    manifests = docs("eventlistener-github-skeleton.yaml")
    spec = manifests["ValidatingAdmissionPolicy"]["spec"]
    assert spec["failurePolicy"] == "Fail"
    assert "system:serviceaccount:fawkes:tekton-triggers-github-sa" in spec["matchConditions"][0]["expression"]
    rules = " ".join(v["expression"] for v in spec["validations"])
    for needle in (
        "pipelineSpec",
        "taskRunSpecs",
        "podTemplate",
        PIPELINE_NAME,
        "golden-path-pipeline-sa",
        "ghcr-push-creds",
    ):
        assert needle in rules
    binding = manifests["ValidatingAdmissionPolicyBinding"]["spec"]
    assert binding["policyName"] == manifests["ValidatingAdmissionPolicy"]["metadata"]["name"]
    assert binding["validationActions"] == ["Deny"]


def test_listener_has_resource_limits() -> None:
    resources = docs("eventlistener-github-skeleton.yaml")["EventListener"]["spec"]["resources"]
    (container,) = resources["kubernetesResource"]["spec"]["template"]["spec"]["containers"]
    assert {"cpu", "memory"} <= set(container["resources"]["requests"])
    assert {"cpu", "memory"} <= set(container["resources"]["limits"])


TIP = "b" * 40


@pytest.mark.parametrize(
    ("tag", "tip", "exit_code", "promotes"),
    [
        (TIP[:7], TIP, 0, True),
        ("a" * 7, TIP, 0, False),  # replayed or out-of-order push
        (TIP[:7], "", 1, False),  # tip unknown: fail, don't promote or silently skip
    ],
)
def test_only_the_tip_of_main_is_promoted(tmp_path: Path, tag: str, tip: str, exit_code: int, promotes: bool) -> None:
    tasks = docs("golden-path-pipeline.yaml")["Pipeline"]["spec"]["tasks"]
    (task,) = [t for t in tasks if t["name"] == "gitops-promote"]
    script = re.sub(
        r"\$\(params\.([a-z-]+)\)", lambda m: tag if m[1] == "new-tag" else m[1], task["taskSpec"]["steps"][0]["script"]
    )
    # Stubs: reaching `git checkout -b` means "would promote".
    script = script.replace("/tmp/gitops", str(tmp_path / "gitops"))
    ref = f"{tip}\trefs/heads/main" if tip else ""
    git = f"""case "$1" in
ls-remote) echo "{ref}" ;;
clone) mkdir -p "{tmp_path}/gitops" ;;
config) ;;
checkout) echo PROMOTING; exit 3 ;;
esac"""
    for name, body in {"apk": "exit 0", "git": git}.items():
        (tmp_path / name).write_text(f"#!/bin/sh\n{body}\n")
        (tmp_path / name).chmod(0o755)
    env = {"PATH": f"{tmp_path}{os.pathsep}/usr/bin:/bin", "GH_TOKEN": "x"}
    result = subprocess.run(
        ["/bin/sh", "-c", script], check=False, env=env, capture_output=True, text=True, cwd=tmp_path
    )
    assert ("PROMOTING" in result.stdout) is promotes
    assert result.returncode == (3 if promotes else exit_code)
