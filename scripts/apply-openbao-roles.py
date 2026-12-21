#!/usr/bin/env python3
"""Apply OpenBao's policies and Kubernetes roles to a running OpenBao (#2529, ADR-037).

OpenBao runs its `initialize` blocks only on first start. This script reads the requests in the
`initialize "roles"` block of platform/apps/openbao/openbao-application.yaml, the one source of
the roles, and replays them as the roles-admin role, so a changed or added role reaches a running
OpenBao without a wipe. roles-admin's own policy and role are skipped: only a fresh start sets them.

Usage: scripts/apply-openbao-roles.py [--dry-run]   (uses the current kubectl context)
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "platform" / "apps" / "openbao" / "openbao-application.yaml"
ALLOWED = ("sys/policies/acl/", "auth/kubernetes/role/")
SELF = {"sys/policies/acl/roles-admin", "auth/kubernetes/role/roles-admin"}
REQUEST = re.compile(
    r'request "([^"]+)" \{\s*operation = "update"\s*path = "([^"]+)"\s*data = \{(.*?)\n\s*\}\n\s*\}', re.DOTALL
)
FIELD = re.compile(r'^\s*(\w+) = (".*"|\[.*\])\s*$', re.MULTILINE)
LOGIN = (
    "export BAO_ADDR=http://127.0.0.1:8200; read -r jwt; "
    'BAO_TOKEN="$(echo "$jwt" | bao write -field=token auth/kubernetes/login role=roles-admin jwt=-)" || exit 3; '
    "export BAO_TOKEN; "
)


def role_requests(app: Path = APP) -> list[dict]:
    """The requests of the `initialize "roles"` block, each as {name, path, data}."""
    values = yaml.safe_load(app.read_text())["spec"]["source"]["helm"]["values"]
    block = values[values.index('initialize "roles"') :]
    requests = []
    for name, path, body in REQUEST.findall(block):
        # HCL strings and lists of strings in these blocks are valid JSON values.
        data = {key: json.loads(value) for key, value in FIELD.findall(body)}
        requests.append({"name": name, "path": path, "data": data})
    return requests


def replay_plan(app: Path = APP) -> list[tuple[str, str]]:
    """(path, JSON body) for each request the script writes, roles-admin's own excluded."""
    plan = []
    for request in role_requests(app):
        path = request["path"]
        if path in SELF:
            continue
        # The path goes into a shell command in the pod, so allow only these prefixes and plain names.
        if not path.startswith(ALLOWED) or not re.fullmatch(r"[a-z0-9/_-]+", path):
            raise SystemExit(f"refusing a path outside policies and roles: {path}")
        plan.append((path, json.dumps(request["data"])))
    return plan


def main() -> int:
    plan = replay_plan()
    if "--dry-run" in sys.argv[1:]:
        for path, _ in plan:
            print(f"would write {path}")
        return 0
    for path, body in plan:
        token = subprocess.run(
            ["kubectl", "-n", "openbao", "create", "token", "openbao-roles-admin", "--duration=10m"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        # The token and the body go on stdin only, so neither shows in a process list.
        subprocess.run(
            [
                "kubectl",
                "-n",
                "openbao",
                "exec",
                "-i",
                "openbao-0",
                "--",
                "sh",
                "-c",
                LOGIN + f"bao write {path} - > /dev/null",
            ],
            input=f"{token}\n{body}",
            text=True,
            check=True,
        )
        print(f"applied {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
