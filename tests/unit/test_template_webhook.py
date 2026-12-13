"""A new python-service repo gets the push webhook that starts its pipeline (#2354).

A scaffolded repo had no webhook, so nothing built it. The template creates one, and Backstage
injects the shared secret the Tekton listener checks through scaffolder.defaultEnvironment, so no
person types it and it never sits in Git.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def _backstage() -> dict:
    app = yaml.safe_load((ROOT / "platform/apps/backstage/backstage-application.yaml").read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])["backstage"]


def _steps() -> list[dict]:
    return yaml.safe_load((ROOT / "templates/python-service/template.yaml").read_text())["spec"]["steps"]


def test_webhook_step_runs_after_publish_and_before_register():
    actions = [s["action"] for s in _steps()]
    assert actions.index("publish:github") < actions.index("github:webhook") < actions.index("catalog:register")


def test_webhook_step_takes_its_url_and_secret_from_the_environment():
    step = next(s for s in _steps() if s["action"] == "github:webhook")["input"]
    assert step["repoUrl"] == "${{ parameters.repoUrl }}"
    assert step["webhookUrl"] == "${{ environment.parameters.webhookUrl }}"
    assert step["webhookSecret"] == "${{ environment.secrets.webhookSecret }}"
    assert step["events"] == ["push"]
    assert step["contentType"] == "json"


def test_backstage_injects_the_shared_secret_from_the_environment_not_git():
    env = _backstage()["appConfig"]["scaffolder"]["defaultEnvironment"]
    assert env["secrets"] == {"webhookSecret": "${GITHUB_WEBHOOK_SECRET}"}
    # The URL is per deployment (cloud, DNS name), so it is read from the environment, not written here (#3055).
    assert env["parameters"]["webhookUrl"] == "${TEKTON_WEBHOOK_URL}"
    var = {e["name"]: e for e in _backstage()["extraEnvVars"]}["GITHUB_WEBHOOK_SECRET"]
    ref = var["valueFrom"]["secretKeyRef"]
    assert (ref["name"], ref["key"]) == ("github-webhook-secret", "secretToken")
    assert ref["optional"] is True  # a missing Secret must not stop the portal starting


def test_backstage_reads_the_webhook_url_from_a_per_deployment_config_map():
    var = {e["name"]: e for e in _backstage()["extraEnvVars"]}["TEKTON_WEBHOOK_URL"]
    ref = var["valueFrom"]["configMapKeyRef"]
    assert (ref["name"], ref["key"]) == ("platform-endpoints", "tekton-webhook-url")
    assert ref["optional"] is True  # a missing ConfigMap must not stop the portal starting


def test_this_deployments_endpoint_is_one_https_config_map_an_adopter_replaces():
    config_map = yaml.safe_load((ROOT / "platform/apps/backstage/platform-endpoints.yaml").read_text())
    assert config_map["kind"] == "ConfigMap" and config_map["metadata"]["name"] == "platform-endpoints"
    url = config_map["data"]["tekton-webhook-url"]
    assert url.startswith("https://") and url.endswith("/tekton-webhook")
    kustomization = yaml.safe_load((ROOT / "platform/apps/backstage/kustomization.yaml").read_text())
    assert "platform-endpoints.yaml" in kustomization["resources"]


def test_no_webhook_url_is_written_in_the_backstage_app():
    text = (ROOT / "platform/apps/backstage/backstage-application.yaml").read_text()
    assert not re.search(r"https?://\S*tekton-webhook", text)
