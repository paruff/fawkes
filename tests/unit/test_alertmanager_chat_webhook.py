"""Alertmanager mounts the chat webhook it is told to read (#1808, #1857)."""

from pathlib import Path, PurePosixPath

import yaml

ROOT = Path(__file__).resolve().parents[2]
PROM_APP = ROOT / "platform/apps/prometheus/prometheus-application.yaml"
README = ROOT / "platform/apps/prometheus/README.md"


def helm_values() -> dict:
    """The chart's Helm values."""
    spec = yaml.safe_load(PROM_APP.read_text())["spec"]
    source = spec.get("source") or spec["sources"][0]
    return yaml.safe_load(source["helm"]["values"])


def alertmanager() -> dict:
    """The alertmanager block of the chart's Helm values."""
    return helm_values()["alertmanager"]


def webhook_files() -> set[str]:
    """Every webhook file a Slack receiver reads."""
    return {
        slack["api_url_file"]
        for receiver in alertmanager()["config"]["receivers"]
        for slack in receiver.get("slack_configs", [])
    }


def test_every_webhook_file_is_mounted_from_the_documented_secret() -> None:
    """Each webhook file comes from an optional mount of the documented Secret."""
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
        # OpenBao holds the URL, so a rebuilt cluster gets it back (#1808).
        assert f"put-secret.sh monitoring alertmanager-slack-webhook {path.name}=-" in README.read_text()


def test_always_firing_alerts_stay_out_of_chat() -> None:
    """The first route drops Watchdog and InfoInhibitor."""
    first = alertmanager()["config"]["route"]["routes"][0]
    assert first["receiver"] == "null"
    assert first["matchers"] == ['alertname =~ "Watchdog|InfoInhibitor"']


def test_team_message_names_what_is_failing() -> None:
    """The team message carries each alert's description."""
    receivers = {r["name"]: r for r in alertmanager()["config"]["receivers"]}
    # The chart's descriptions carry namespace and pod; Slack's default text is empty.
    assert ".Annotations.description" in receivers["platform-team"]["slack_configs"][0]["text"]


def test_crash_loop_message_gives_the_restart_count() -> None:
    """#1857 asks for pod, namespace and restart count; the chart's text has no count."""
    note = helm_values()["defaultRules"]["additionalRuleAnnotations"]["KubePodCrashLooping"]["description"]
    assert "$labels.namespace" in note and "$labels.pod" in note
    assert "kube_pod_container_status_restarts_total" in note
