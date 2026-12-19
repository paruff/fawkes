"""Kyverno reads the private golden-path packages with its own read-only credential (#3058, AC-BETA-06).

Without it verifyImages cannot tell a signed image from an unsigned one. The push credential must not be reused.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SECRETS = ROOT / "platform/apps/openbao-secrets/externalsecrets.yaml"
KYVERNO = ROOT / "platform/apps/kyverno/kyverno-application.yaml"
NAME = "ghcr-pull-creds"


def _external_secret() -> dict:
    docs = [d for d in yaml.safe_load_all(SECRETS.read_text()) if d]
    (es,) = [d for d in docs if d.get("kind") == "ExternalSecret" and d["metadata"]["name"] == NAME]
    return es


def test_the_pull_secret_is_synced_into_the_kyverno_namespace_as_a_docker_config() -> None:
    es = _external_secret()
    assert es["metadata"]["namespace"] == "kyverno"
    assert es["spec"]["target"]["template"]["type"] == "kubernetes.io/dockerconfigjson"


def test_it_reads_its_own_openbao_key_not_the_push_credential() -> None:
    keys = [d["extract"]["key"] for d in _external_secret()["spec"]["dataFrom"]]
    assert keys == [f"kyverno/{NAME}"]


def test_the_kyverno_chart_is_given_that_secret_for_image_verification() -> None:
    (app,) = [d for d in yaml.safe_load_all(KYVERNO.read_text()) if d]
    values = yaml.safe_load(app["spec"]["source"]["helm"]["values"])
    assert values["existingImagePullSecrets"] == [NAME]
