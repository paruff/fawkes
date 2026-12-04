"""Read-only checks of the crash-loop to chat wiring on a running cluster (#1808)."""

import json
import subprocess

from pytest_bdd import given, parsers, scenarios, then

scenarios("../features/crashloop-notification.feature")

NAMESPACE = "monitoring"
POD = "alertmanager-prometheus-alertmanager-0"


def kubectl(*args: str) -> str:
    """Run a kubectl command in the monitoring namespace and return its output."""
    result = subprocess.run(
        ["kubectl", "-n", NAMESPACE, *args], check=False, capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 0, f"kubectl {' '.join(args)}: {result.stderr.strip()}"
    return result.stdout


@given("the Prometheus stack is running")
def stack_is_running() -> None:
    """The Alertmanager pod is up."""
    assert kubectl("get", "pod", POD, "-o", "jsonpath={.status.phase}") == "Running"


@then(parsers.parse('a "{alert}" alert rule is loaded'))
def alert_rule_is_loaded(alert: str) -> None:
    """A PrometheusRule defines the alert."""
    items = json.loads(kubectl("get", "prometheusrules", "-o", "json"))["items"]
    rules = [r for i in items for g in i["spec"]["groups"] for r in g["rules"]]
    assert any(r.get("alert") == alert for r in rules), f"no {alert} rule in {NAMESPACE}"


@then("the Alertmanager pod can read the chat webhook file")
def webhook_file_is_readable() -> None:
    """The mounted webhook file exists and is not empty."""
    # test -s keeps the URL itself out of the test output.
    kubectl("exec", POD, "-c", "alertmanager", "--", "test", "-s", "/etc/alertmanager/secrets/slack-webhook-url")
