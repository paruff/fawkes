"""SonarQube's monitoring passcode is generated per cluster, never committed (#3052, #2437)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "platform" / "apps" / "sonarqube-application.yaml"


def _values() -> dict:
    spec = yaml.safe_load(APP.read_text())["spec"]
    source = spec.get("source") or spec["sources"][0]
    return yaml.safe_load(source["helm"]["values"])


def test_no_passcode_in_git() -> None:
    assert "monitoringPasscode" not in _values()


def test_passcode_comes_from_a_secret() -> None:
    values = _values()
    assert values["monitoringPasscodeSecretName"] == "sonarqube-monitoring"
    assert values["monitoringPasscodeSecretKey"] == "passcode"


def test_passcode_is_generated_and_synced_from_openbao() -> None:
    assert "store fawkes sonarqube-monitoring sonarqube_monitoring" in (ROOT / "scripts/store-secrets.sh").read_text()
    secrets = (ROOT / "platform/apps/openbao-secrets/externalsecrets.yaml").read_text()
    assert "{name: sonarqube-monitoring, namespace: fawkes}" in secrets
    assert "{extract: {key: fawkes/sonarqube-monitoring}}" in secrets
