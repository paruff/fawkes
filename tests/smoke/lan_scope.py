"""What the k3s-lan smoke runs don't require, named once with the reason for each (#3447).

The LAN runs set REQUIRED_APPS_FILE (scripts/test-live-lan-report.sh and the LAN release gate); AKS runs don't, so off
the LAN nothing here applies. An exempt item is reported as a warning by name, never skipped silently. Adding an entry
needs a reviewer: a wrong one hides a real problem.
"""

import os
import warnings
from pathlib import Path

# The LAN has no GitHub OAuth app: its Dex has only the test users, and Backstage and Grafana start without their
# sign-in Secret. The Slack webhook isn't stored there. Same as scripts/preflight.sh's defaults (a unit test keeps
# them equal).
LAN_OPTIONAL_SECRETS = {
    "argocd/argocd-github-oauth": "no GitHub OAuth app on the LAN; Dex signs in the test users",
    "fawkes/backstage-github-oauth": "no GitHub OAuth app on the LAN",
    "monitoring/grafana-github-oauth": "no GitHub OAuth app on the LAN",
    "monitoring/alertmanager-slack-webhook": "the Slack webhook isn't stored on the LAN",
}

# Public hosts issued by letsencrypt-prod over HTTP-01: Let's Encrypt can't reach the LAN, so they never become Ready.
LAN_OPTIONAL_CERTIFICATES = {
    "fawkes/backstage-tls": "public host, issued over HTTP-01, which can't reach the LAN",
    "fawkes/github-push-listener-tls": "public host, issued over HTTP-01, which can't reach the LAN",
    "monitoring/grafana-tls": "public host, issued over HTTP-01, which can't reach the LAN",
}


def on_lan() -> bool:
    return bool(os.environ.get("REQUIRED_APPS_FILE"))


def required_apps() -> set[str] | None:
    """The LAN's required Argo CD applications (scripts/lib/lan-required-apps.txt); None off the LAN."""
    path = os.environ.get("REQUIRED_APPS_FILE")
    if not path:
        return None
    lines = (line.strip() for line in Path(path).read_text(encoding="utf-8").splitlines())
    return {line for line in lines if line and not line.startswith("#")}


def split(names: list[str], optional: dict[str, str]) -> list[str]:
    """Return the names that fail; on the LAN, warn about each optional one instead."""
    if not on_lan():
        return names
    for name in names:
        if name in optional:
            warnings.warn(f"{name} is not ready, not required on k3s-lan: {optional[name]}", stacklevel=2)
    return [name for name in names if name not in optional]


def not_required_apps(names: list[str], apps: set[str]) -> dict[str, str]:
    """On the LAN, the names (or `namespace/name`) that belong to a deployed Argo CD application the LAN doesn't
    require, with the reason; nothing off the LAN."""
    required = required_apps()
    if required is None:
        return {}
    why = "its application isn't in scripts/lib/lan-required-apps.txt"
    return {n: why for n in names if (app := n.rsplit("/", 1)[-1]) in apps and app not in required}
