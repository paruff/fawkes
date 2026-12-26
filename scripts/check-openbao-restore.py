#!/usr/bin/env python3
"""Prove OpenBao's backup restores, with a secret written before it (#3486, task 4).

1. Writes a canary secret, the --run-id, to secret/recovery-canary in the live OpenBao as secrets-writer.
   This is the one write to the live OpenBao; the key holds only the last run's id.
2. Runs the nightly backup now (a Job from CronJob openbao-backup), which stops OpenBao for a minute or two,
   and reads the uploaded blob's name from its log.
3. Starts pod openbao-restore-check in the openbao namespace: it downloads that blob into an emptyDir and
   runs OpenBao on it with the cluster's static unseal key. The live volume is not touched.
4. Logs in to the restored copy as secrets-writer and reads the canary. The check passes when it matches.
5. Deletes the restore pod and the Job, also when a step fails.

--context names the cluster and is required, so a run never lands on whichever cluster is current.
Needs a kubectl context that can exec into openbao pods, create tokens and Jobs, and create pods there.
The JWT goes only on stdin and never leaves the pod. Exits 0 when the canary is read back, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from typing import Any

CASE = "secret written before the backup is readable after the restore"
NS = "openbao"
POD = "openbao-restore-check"
JWT_LIFETIME = "10m"
RUN_ID = re.compile(r"^[A-Za-z0-9._-]{1,50}$")
AZURE_CLI = "mcr.microsoft.com/azure-cli:2.94.1@sha256:32a819682322c5479caff119b47bf5d74ee2c745f779220b719046560c37903a"
LOGIN = (
    'export BAO_ADDR=http://127.0.0.1:8200; read -r jwt; BAO_TOKEN="$(echo "$jwt" | '
    'bao write -field=token auth/kubernetes/login role=secrets-writer jwt=-)" || exit 3; export BAO_TOKEN; '
)
CONFIG = """listener "tcp" {
  tls_disable = 1
  address = "127.0.0.1:8200"
}
storage "pebbledb" {
  path = "/openbao/data/pebbledb"
}
seal "static" {
  current_key_id = "fawkes-1"
  current_key = "file:///openbao/unseal/key"
}
"""


class StepFailed(Exception):
    """A step of the check failed; the message says which."""


class Kubectl:
    def __init__(self, binary: str, context: str) -> None:
        self.command = [binary, "--context", context]

    def run(self, *args: str, stdin: str | None = None, check: bool = True) -> str:
        proc = subprocess.run([*self.command, *args], input=stdin, capture_output=True, text=True, check=False)
        if check and proc.returncode != 0:
            raise StepFailed(f"kubectl {' '.join(args[:3])} failed: {proc.stderr.strip()[:300]}")
        return proc.stdout

    def token(self) -> str:
        account = "openbao-secrets-writer"
        return self.run("create", "token", account, "-n", NS, "--duration", JWT_LIFETIME).strip()


def restore_pod(image: str, container: str, blob: str) -> dict[str, Any]:
    secure = {"allowPrivilegeEscalation": False, "capabilities": {"drop": ["ALL"]}}
    mounts = [{"name": "data", "mountPath": "/openbao/data"}]
    return {
        "apiVersion": "v1",
        "kind": "Pod",
        "metadata": {"name": POD, "namespace": NS},
        "spec": {
            "serviceAccountName": "openbao",
            "restartPolicy": "Never",
            "securityContext": {
                "runAsNonRoot": True,
                "runAsUser": 100,
                "runAsGroup": 1000,
                "fsGroup": 1000,
                "seccompProfile": {"type": "RuntimeDefault"},
            },
            "initContainers": [
                {
                    "name": "download",
                    "image": AZURE_CLI,
                    "command": ["/bin/sh", "-ec"],
                    "args": [
                        (
                            'az storage blob download --only-show-errors --no-progress --container-name "$CONTAINER" '
                            '--name "$BLOB" --file /tmp/openbao.tar.gz && bsdtar -xzf /tmp/openbao.tar.gz -C /openbao/data'
                        )
                    ],
                    "env": [
                        {"name": "HOME", "value": "/tmp"},
                        {"name": "CONTAINER", "value": container},
                        {"name": "BLOB", "value": blob},
                    ],
                    "envFrom": [{"secretRef": {"name": "openbao-backups"}}],
                    "securityContext": secure,
                    "resources": {
                        "requests": {"cpu": "50m", "memory": "256Mi"},
                        "limits": {"cpu": "500m", "memory": "512Mi"},
                    },
                    "volumeMounts": [*mounts, {"name": "tmp", "mountPath": "/tmp"}],
                }
            ],
            "containers": [
                {
                    "name": "openbao",
                    "image": image,
                    "command": ["bao", "server", "-config=/openbao/config/config.hcl"],
                    "securityContext": secure,
                    "resources": {
                        "requests": {"cpu": "50m", "memory": "128Mi"},
                        "limits": {"cpu": "500m", "memory": "256Mi"},
                    },
                    "volumeMounts": [
                        *mounts,
                        {"name": "config", "mountPath": "/openbao/config", "readOnly": True},
                        {"name": "unseal-key", "mountPath": "/openbao/unseal", "readOnly": True},
                    ],
                }
            ],
            "volumes": [
                {"name": "data", "emptyDir": {"sizeLimit": "3Gi"}},
                {"name": "tmp", "emptyDir": {"sizeLimit": "3Gi"}},
                {"name": "config", "configMap": {"name": POD}},
                {"name": "unseal-key", "secret": {"secretName": "openbao-unseal-key", "defaultMode": 0o400}},
            ],
        },
    }


def check(args: argparse.Namespace, k: Kubectl) -> str | None:
    """None when the canary is read back from the restored copy, otherwise why not."""
    payload = json.dumps({"run-id": args.run_id})
    k.run(
        "exec", "-i", "-n", NS, "openbao-0", "--", "sh", "-c",
        LOGIN + "bao kv put -mount=secret recovery-canary - > /dev/null",
        stdin=f"{k.token()}\n{payload}\n",
    )  # fmt: skip

    job = job_name(args.run_id)
    k.run("create", "job", job, "-n", NS, "--from=cronjob/openbao-backup")
    try:
        k.run("wait", f"job/{job}", "-n", NS, "--for=condition=complete", f"--timeout={int(args.timeout)}s")
    except StepFailed:
        return f"backup job {job} did not complete within {args.timeout:g}s"
    found = re.search(r"uploaded (openbao/\S+\.tar\.gz)", k.run("logs", f"job/{job}", "-n", NS))
    if not found:
        return f"backup job {job} did not report an uploaded blob"

    dest = k.run(
        "get", "objectstore", args.object_store, "-n", "fawkes", "-o", "jsonpath={.spec.configuration.destinationPath}"
    )
    image = k.run("get", "pod", "openbao-0", "-n", NS, "-o", "jsonpath={.spec.containers[0].image}").strip()
    k.run("apply", "-f", "-", stdin=json.dumps(configmap()))
    k.run("apply", "-f", "-", stdin=json.dumps(restore_pod(image, dest.rsplit("/", 1)[-1], found.group(1))))

    for _ in range(args.tries):
        status = ["exec", "-n", NS, POD, "-c", "openbao", "--", "sh", "-c", "BAO_ADDR=http://127.0.0.1:8200 bao status"]
        if subprocess.run([*k.command, *status], capture_output=True, check=False).returncode == 0:
            break
        time.sleep(args.poll)
    else:
        return "the restored copy did not unseal"

    got = k.run(
        "exec", "-i", "-n", NS, POD, "-c", "openbao", "--", "sh", "-c",
        LOGIN + "bao kv get -mount=secret -field=run-id recovery-canary",
        stdin=f"{k.token()}\n",
    ).strip()  # fmt: skip
    if got != args.run_id:
        return f"canary {args.run_id} is missing from the restored copy"
    return None


def job_name(run_id: str) -> str:
    return f"openbao-backup-check-{run_id.lower().replace('_', '-').replace('.', '-')}"[:63].rstrip("-")


def configmap() -> dict[str, Any]:
    return {
        "apiVersion": "v1",
        "kind": "ConfigMap",
        "metadata": {"name": POD, "namespace": NS},
        "data": {"config.hcl": CONFIG},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--context", required=True, help="kubeconfig context of the cluster to check")
    parser.add_argument("--run-id", required=True, help="Letters, digits, . _ - only")
    parser.add_argument("--kubectl", default="kubectl")
    parser.add_argument("--object-store", default="db-shared-backups")
    parser.add_argument("--timeout", type=float, default=1800, help="Seconds for the backup job")
    parser.add_argument("--tries", type=int, default=40, help="Unseal checks of the restored copy")
    parser.add_argument("--poll", type=float, default=5)
    args = parser.parse_args(argv)
    if not args.context.strip():
        parser.error("--context is empty: kubectl would use the current cluster")
    if not RUN_ID.match(args.run_id):
        parser.error("--run-id may hold only letters, digits, '.', '_' and '-'")

    k = Kubectl(args.kubectl, args.context)
    try:
        failure = check(args, k)
    except StepFailed as exc:
        failure = str(exc)
    finally:
        k.run("delete", "pod", POD, "-n", NS, "--ignore-not-found", "--wait=false", check=False)
        k.run("delete", "configmap", POD, "-n", NS, "--ignore-not-found", check=False)
        k.run("delete", "job", job_name(args.run_id), "-n", NS, "--ignore-not-found", "--wait=false", check=False)

    print(f"FAIL: {CASE}: {failure}" if failure else f"PASS: {CASE}")
    return 1 if failure else 0


if __name__ == "__main__":
    sys.exit(main())
