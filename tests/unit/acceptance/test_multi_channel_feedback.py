"""Steps for multi_channel_feedback.feature: the real manifests, CLI defaults, Backstage config and Grafana dashboard."""

import json
import re
from pathlib import Path
from typing import Any

import yaml
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("multi_channel_feedback.feature")

ROOT = Path(__file__).resolve().parents[3]
DEPLOYED = ROOT / "platform/apps"
SERVICE = ROOT / "platform/apps-deferred/feedback-service"
BOT = ROOT / "platform/apps-deferred/feedback-bot"


def docs(path: Path) -> list[dict[str, Any]]:
    return [d for d in yaml.safe_load_all(path.read_text()) if d]


def env(container: dict[str, Any], name: str) -> dict[str, Any]:
    return next(e for e in container["env"] if e["name"] == name)


def container(path: Path) -> dict[str, Any]:
    [workload] = [d for d in docs(path) if d["kind"] in ("Deployment", "CronJob")]
    spec = workload["spec"]
    pod = spec["jobTemplate"]["spec"]["template"] if workload["kind"] == "CronJob" else spec["template"]
    return pod["spec"]["containers"][0]


@given("the central feedback service's address in the cluster", target_fixture="address")
def address() -> str:
    [service] = docs(SERVICE / "service.yaml")
    port = next(p["port"] for p in service["spec"]["ports"] if p["name"] == "http")
    namespace = service["metadata"]["namespace"]
    return f"http://{service['metadata']['name']}.{namespace}.svc.cluster.local:{port}"


@then("the Mattermost bot sends feedback to that address")
def bot_address(address: str) -> None:
    assert env(container(BOT / "deployment.yaml"), "FEEDBACK_API_URL")["value"] == address


@then("the feedback CLI sends feedback to that address by default")
def cli_address(address: str) -> None:
    config = (ROOT / "services/feedback-cli/feedback_cli/config.py").read_text()
    default = re.search(r"api_url: str = Field\(\s*default=\"([^\"]+)\"", config)
    assert default and default.group(1) == address


@then("the automation job calls that address")
def automation_address(address: str) -> None:
    assert env(container(SERVICE / "cronjob-automation.yaml"), "FEEDBACK_SERVICE_URL")["value"] == address


@then(parsers.parse('Backstage proxies the widget\'s "{path}" to that address'))
def backstage_proxy(address: str, path: str) -> None:
    widget = yaml.safe_load(docs(DEPLOYED / "backstage/plugins/feedback-widget.yaml")[0]["data"]["plugin-config.yaml"])
    assert widget["feedback"]["apiEndpoint"] == path
    configmap = docs(DEPLOYED / "backstage/app-config.yaml")[0]
    proxy = yaml.safe_load(configmap["data"]["app-config.yaml"])["proxy"]
    endpoints = proxy.get("endpoints", proxy)
    target = endpoints[path]["target"] if isinstance(endpoints[path], dict) else endpoints[path]
    assert target.rstrip("/") in (address, address.replace(".svc.cluster.local", ".svc"))


@when("I look at the automation job", target_fixture="job")
def job() -> dict[str, Any]:
    [cronjob] = [d for d in docs(SERVICE / "cronjob-automation.yaml") if d["kind"] == "CronJob"]
    return cronjob


@then("it runs every 15 minutes")
def every_15_minutes(job: dict[str, Any]) -> None:
    assert job["spec"]["schedule"] == "*/15 * * * *"


@then("it asks the feedback service to process validated feedback with the admin token")
def processes(job: dict[str, Any]) -> None:
    automation = job["spec"]["jobTemplate"]["spec"]["template"]["spec"]["containers"][0]
    script = " ".join(automation.get("command", []) + automation.get("args", []))
    assert '-X POST "${FEEDBACK_SERVICE_URL}/api/v1/automation/process-validated' in script
    assert '"Authorization: Bearer ${ADMIN_TOKEN}"' in script
    assert env(automation, "ADMIN_TOKEN")["valueFrom"]["secretKeyRef"]["name"] == "feedback-admin-token"


@when("I look at the feedback analytics dashboard", target_fixture="charted")
def charted() -> set[str]:
    dashboard = json.loads((DEPLOYED / "grafana/dashboards/feedback-analytics.json").read_text())
    dashboard = dashboard.get("dashboard", dashboard)

    def exprs(panels: list[dict[str, Any]]) -> list[str]:
        return [t["expr"] for p in panels for t in p.get("targets", []) if "expr" in t] + [
            e for p in panels for e in exprs(p.get("panels", []))
        ]

    names = {n for e in exprs(dashboard["panels"]) for n in re.findall(r"\b((?:feedback|nps)_[a-z_]+)", e)}
    assert names, "the dashboard charts no feedback metrics"
    return names


@then("every metric it charts is defined by the feedback service")
def defined(charted: set[str]) -> None:
    source = (ROOT / "services/feedback/app/metrics.py").read_text()
    exported = set(re.findall(r"\b(?:Counter|Gauge|Histogram|Summary)\(\s*\"([a-z_]+)\"", source))
    series = {re.sub(r"_(bucket|count|sum)$", "", name) for name in charted}
    assert series <= exported, f"charted but not exported: {sorted(series - exported)}"


@then(parsers.parse('the "{name}" ServiceMonitor scrapes its service\'s "{port}" port'))
def scraped(name: str, port: str) -> None:
    folder = BOT if name == "feedback-bot" else SERVICE
    [monitor] = docs(folder / "servicemonitor.yaml")
    [service] = docs(folder / "service.yaml")
    assert monitor["spec"]["selector"]["matchLabels"].items() <= service["metadata"]["labels"].items()
    assert port in {e["port"] for e in monitor["spec"]["endpoints"]}
    assert port in {p["name"] for p in service["spec"]["ports"]}


@then("the feedback service is synced to the cluster like the bot and the dashboard")
def synced() -> None:
    assert (DEPLOYED / "feedback-service").is_dir(), "feedback-service is still in platform/apps-deferred/"
