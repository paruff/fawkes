"""Alertmanager mounts the chat webhook it is told to read (#1808, #1857)."""

from pathlib import Path, PurePosixPath

import yaml

ROOT = Path(__file__).resolve().parents[2]
PROM_APP = ROOT / "platform/apps/prometheus/prometheus-application.yaml"
README = ROOT / "platform/apps/prometheus/README.md"


def alertmanager() -> dict:
    spec = yaml.safe_load(PROM_APP.read_text())["spec"]
    source = spec.get("source") or spec["sources"][0]
    return yaml.safe_load(source["helm"]["values"])["alertmanager"]


def webhook_files() -> set[str]:
    return {
        slack["api_url_file"]
        for receiver in alertmanager()["config"]["receivers"]
        for slack in receiver.get("slack_configs", [])
    }


def test_every_webhook_file_is_mounted_from_the_documented_secret() -> None:
    spec = alertmanager()["alertmanagerSpec"]
    secrets = {v["name"]: v["secret"] for v in spec.get("volumes", []) if "secret" in v}
    mounts = {m["mountPath"]: secrets.get(m["name"]) for m in spec.get("volumeMounts", [])}
    files = webhook_files()
    assert files
    for path in map(PurePosixPath, files):
        secret = mounts.get(str(path.parent))
        assert secret, f"{path} is not mounted"
        assert secret["secretName"] == "alertmanager-slack-webhook"
        # Alertmanager must still start on a cluster that has no webhook yet.
        assert secret["optional"] is True
        assert f"--from-literal={path.name}=" in README.read_text()
