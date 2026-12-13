"""Steps for penpot_integration.feature: the real Penpot manifests, Backstage config, mapping and guide."""

import re
from pathlib import Path
from typing import Any

import yaml
from pytest_bdd import parsers, scenarios, then, when

scenarios("penpot_integration.feature")

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
PENPOT = ROOT / "platform/apps-deferred/penpot/deployment.yaml"
BACKSTAGE = ROOT / "platform/apps/backstage"


def manifests() -> dict[str, dict[str, Any]]:
    return {f"{d['kind']}/{d['metadata']['name']}": d for d in yaml.safe_load_all(PENPOT.read_text()) if d}


def container(name: str) -> dict[str, Any]:
    return manifests()[f"Deployment/{name}"]["spec"]["template"]["spec"]["containers"][0]


def service_url(name: str) -> str:
    service = manifests()[f"Service/{name}"]
    port = service["spec"]["ports"][0]["port"]
    return f"http://{name}.{service['metadata']['namespace']}.svc:{port}"


@when(parsers.parse('I look at the "{part}" deployment'), target_fixture="part")
def part(part: str) -> dict[str, Any]:
    return container(part)


@then(parsers.parse("it listens on port {port:d} with limits of {cpu} CPU and {memory} memory"))
def sized(part: dict[str, Any], port: int, cpu: str, memory: str) -> None:
    assert port in [p["containerPort"] for p in part["ports"]]
    assert part["resources"]["limits"] == {"cpu": cpu, "memory": memory}


@then(parsers.parse('its health is checked at "{path}"'))
def probed(part: dict[str, Any], path: str) -> None:
    for probe in ("livenessProbe", "readinessProbe"):
        assert part[probe]["httpGet"]["path"] == path, probe


@when("I look at the Penpot ingress", target_fixture="ingress")
def ingress() -> dict[str, Any]:
    return manifests()["Ingress/penpot"]


@then(
    parsers.parse(
        '"{host}/api" goes to the backend and "{host2}/" to the frontend, over TLS',
    )
)
def routed(ingress: dict[str, Any], host: str, host2: str) -> None:
    [rule] = ingress["spec"]["rules"]
    routes = {p["path"]: p["backend"]["service"]["name"] for p in rule["http"]["paths"]}
    assert rule["host"] == host == host2
    assert routes == {"/api": "penpot-backend", "/": "penpot-frontend"}
    assert host in ingress["spec"]["tls"][0]["hosts"]


@then(parsers.parse('Penpot stores its assets on the "{claim}" volume mounted in the backend'))
def stored(claim: str) -> None:
    directory = manifests()["ConfigMap/penpot-config"]["data"]["PENPOT_STORAGE_ASSETS_FS_DIRECTORY"]
    pod = manifests()["Deployment/penpot-backend"]["spec"]["template"]["spec"]
    volume = next(v["name"] for v in pod["volumes"] if v.get("persistentVolumeClaim", {}).get("claimName") == claim)
    mount = next(m["mountPath"] for m in pod["containers"][0]["volumeMounts"] if m["name"] == volume)
    assert f"PersistentVolumeClaim/{claim}" in manifests()
    assert directory.startswith(mount.rstrip("/") + "/")


@then(parsers.parse('Backstage proxies "{path}" to the Penpot backend service\'s API'))
def proxied(path: str) -> None:
    configmap = yaml.safe_load((BACKSTAGE / "app-config.yaml").read_text())
    proxy = yaml.safe_load(configmap["data"]["app-config.yaml"])["proxy"]
    endpoints = proxy.get("endpoints", proxy)
    assert endpoints[path]["target"] == f"{service_url('penpot-backend')}/api/"


@when("I read the Penpot component mapping", target_fixture="mappings")
def mappings() -> list[dict[str, Any]]:
    docs = yaml.safe_load_all((BACKSTAGE / "plugins/penpot-viewer.yaml").read_text())
    [configmap] = [d for d in docs if d and d["metadata"]["name"] == "penpot-component-mapping"]
    return yaml.safe_load(configmap["data"]["penpot-component-mapping.yaml"])["mappings"]


@then(parsers.parse("it maps at least {count:d} Penpot components"))
def enough(mappings: list[dict[str, Any]], count: int) -> None:
    assert len({m["penpotComponent"] for m in mappings}) >= count


@then("every mapped design system component exists in the design system")
def real_components(mappings: list[dict[str, Any]]) -> None:
    components = ROOT / "design-system/src/components"
    missing = sorted(
        {m["designSystemComponent"] for m in mappings if not (components / m["designSystemComponent"]).is_dir()}
    )
    assert not missing, f"mapped but not in the design system: {missing}"


@when("I read the design-to-code workflow guide", target_fixture="guide")
def guide() -> Path:
    return DOCS / "how-to/design-to-code-workflow.md"


@then("it has guidance for designers, developers and QA, and troubleshooting")
def roles(guide: Path) -> None:
    sections = set(re.findall(r"^#{2,3} (.+)$", guide.read_text(), flags=re.MULTILINE))
    expected = {"For Designers", "For Developers", "6. Quality Assurance", "Troubleshooting"}
    assert expected <= sections, f"missing: {sorted(expected - sections)}"


@then("Penpot's database password and secret key come from OpenBao, not the manifests")
def not_committed() -> None:
    assert "Secret/penpot-secrets" not in manifests(), "the Secret, with its values, is committed in deployment.yaml"
