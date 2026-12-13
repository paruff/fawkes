"""Storybook documents every component, and its deferred deployment is routed and wired end to end (KL-19).

Replaces tests/bdd/features/design-system-storybook.feature. The Storybook app is in platform/apps-deferred, so these
check the repo; a running Storybook belongs in `make test-live` once it is activated.
"""

import json
import re
from functools import cache
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
DS = ROOT / "design-system"
DEFERRED = ROOT / "platform/apps-deferred"


@cache
def manifests() -> dict[str, dict]:
    docs = yaml.safe_load_all((DEFERRED / "design-system/deployment.yaml").read_text())
    return {d["kind"]: d for d in docs if d}


def container() -> dict:
    return manifests()["Deployment"]["spec"]["template"]["spec"]["containers"][0]


def components() -> set[str]:
    return {p.name for p in (DS / "src/components").iterdir() if p.is_dir()}


def catalog() -> list[dict]:
    return list(yaml.safe_load_all((DS / "catalog-info.yaml").read_text()))


def storybook_main() -> str:
    return (DS / ".storybook/main.ts").read_text()


@pytest.mark.parametrize("component", sorted(components()))
def test_every_component_has_a_story(component: str) -> None:
    assert list((DS / "src/components" / component).glob("*.stories.tsx"))


def test_catalog_lists_exactly_the_components_with_correct_counts() -> None:
    definition = catalog()[1]["spec"]["definition"]
    sections = re.findall(r"### \w+ Components \((\d+)\)\n((?:- \w+\n)+)", definition)
    listed = [re.findall(r"- (\w+)", body) for _, body in sections]
    assert [int(n) for n, _ in sections] == [len(names) for names in listed]
    assert sorted(n for names in listed for n in names) == sorted(components())


def test_design_tokens_page_is_a_story() -> None:
    assert (DS / "src/DesignTokens.mdx").exists()
    assert "'../src/**/*.mdx'" in storybook_main()


def test_accessibility_addon_is_installed_and_enabled() -> None:
    assert "@storybook/addon-a11y" in json.loads((DS / "package.json").read_text())["devDependencies"]
    assert "'@storybook/addon-a11y'" in storybook_main()


def test_service_port_80_reaches_the_port_nginx_listens_on() -> None:
    svc = manifests()["Service"]["spec"]
    listen = re.search(r"listen (\d+);", (DS / "nginx.conf").read_text())
    assert listen
    assert (svc["type"], svc["ports"][0]["port"]) == ("ClusterIP", 80)
    assert svc["ports"][0]["targetPort"] == container()["ports"][0]["containerPort"] == int(listen[1])
    assert f"EXPOSE {listen[1]}" in (DS / "Dockerfile").read_text()


def test_service_selects_the_pods() -> None:
    labels = manifests()["Deployment"]["spec"]["template"]["metadata"]["labels"]
    assert manifests()["Service"]["spec"]["selector"].items() <= labels.items()


def test_ingress_routes_its_tls_host_to_the_service() -> None:
    spec = manifests()["Ingress"]["spec"]
    backend = spec["rules"][0]["http"]["paths"][0]["backend"]["service"]
    assert backend == {"name": manifests()["Service"]["metadata"]["name"], "port": {"number": 80}}
    assert spec["tls"] == [{"hosts": [spec["rules"][0]["host"]], "secretName": "design-system-tls"}]


def test_backstage_storybook_link_points_at_the_ingress_host() -> None:
    host = manifests()["Ingress"]["spec"]["rules"][0]["host"]
    meta = catalog()[0]["metadata"]
    storybook = [link["url"] for link in meta["links"] if link["title"] == "Storybook Documentation"]
    assert storybook == [meta["annotations"]["storybook.io/url"]]
    assert storybook[0].split("://")[1] == host


@pytest.mark.parametrize("probe", ["livenessProbe", "readinessProbe"])
def test_probes_hit_the_http_port(probe: str) -> None:
    assert container()[probe]["httpGet"]["port"] == "http"


def test_argocd_application_syncs_the_design_system_dir_automatically() -> None:
    app = yaml.safe_load((DEFERRED / "design-system-application.yaml").read_text())["spec"]
    assert app["source"]["path"] == "platform/apps/design-system"  # deferred: activate with `git mv` (README)
    assert app["syncPolicy"]["automated"] == {"prune": True, "selfHeal": True, "allowEmpty": False}


@pytest.mark.xfail(
    strict=True,
    reason="readOnlyRootFilesystem with only /tmp writable: nginx exits with 'mkdir() /var/cache/nginx/client_temp "
    "failed (30: Read-only file system)' (reproduced with docker run --read-only --user 65534). Mount emptyDirs at "
    "/var/cache/nginx and /var/run (#2829).",
)
def test_nginx_has_writable_cache_and_pid_dirs() -> None:
    mounts = {m["mountPath"] for m in container()["volumeMounts"]}
    assert {"/var/cache/nginx", "/var/run"} <= mounts
