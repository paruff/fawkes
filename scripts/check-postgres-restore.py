#!/usr/bin/env python3
"""Prove the shared Postgres cluster's backup restores, with data written before it (#3486, task 4).

1. Writes a canary row, keyed by --run-id, to table recovery_canary in the live cluster's `app` database.
   This is the one write to the live cluster; the table holds only these rows.
2. Takes an on-demand Backup through the Barman Cloud Plugin and waits for it to complete.
3. Creates the throwaway namespace (default restore-check), copies the ObjectStore and the Secrets it
   names into it, and restores a new Cluster there from the backup.
4. Reads the canary row from the restored cluster. The check passes when the row is there.
5. Deletes the throwaway namespace, also when a step fails.

Needs a kubectl context that can exec into the live cluster's pods, create Backups, and create and delete
the throwaway namespace. With --junit, writes one test case for scripts/write-suite-report.py.
Exits 0 when the row is read back, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

CASE = "row written before the backup is readable after the restore"
PLUGIN = "barman-cloud.cloudnative-pg.io"
RUN_ID = re.compile(r"^[A-Za-z0-9._-]{1,50}$")


class StepFailed(Exception):
    """A step of the check failed; the message says which."""


class Kubectl:
    def __init__(self, binary: str) -> None:
        self.binary = binary

    def run(self, *args: str, stdin: str | None = None, check: bool = True) -> str:
        proc = subprocess.run([self.binary, *args], input=stdin, capture_output=True, text=True, check=False)
        if check and proc.returncode != 0:
            raise StepFailed(f"kubectl {' '.join(args[:3])} failed: {proc.stderr.strip()[:300]}")
        return proc.stdout

    def apply(self, obj: dict[str, Any]) -> None:
        self.run("apply", "-f", "-", stdin=json.dumps(obj))


def secret_names(node: Any) -> set[str]:
    """Names of the Secrets an ObjectStore spec refers to ({name, key} pairs)."""
    found: set[str] = set()
    if isinstance(node, dict):
        if isinstance(node.get("name"), str) and "key" in node:
            found.add(node["name"])
        for value in node.values():
            found |= secret_names(value)
    elif isinstance(node, list):
        for value in node:
            found |= secret_names(value)
    return found


def moved(obj: dict[str, Any], namespace: str) -> dict[str, Any]:
    """A copy of obj for another namespace, without the fields the API server owns."""
    copy = {k: v for k, v in obj.items() if k != "status"}
    copy["metadata"] = {"name": obj["metadata"]["name"], "namespace": namespace}
    return copy


def check(args: argparse.Namespace, k: Kubectl) -> str | None:
    """None when the canary row is read back from the restore, otherwise why not."""
    ns, cluster, restore_ns = args.namespace, args.cluster, args.restore_namespace
    primary = (
        k.run("get", "cluster", cluster, "-n", ns, "-o", "jsonpath={.status.currentPrimary}").strip() or f"{cluster}-1"
    )
    image = k.run("get", "cluster", cluster, "-n", ns, "-o", "jsonpath={.spec.imageName}").strip()

    k.run(
        "exec", "-n", ns, primary, "-c", "postgres", "--",
        "psql", "-d", args.database, "-v", "ON_ERROR_STOP=1", "-tAc",
        "CREATE TABLE IF NOT EXISTS recovery_canary (run_id text PRIMARY KEY, written_at timestamptz NOT NULL DEFAULT now()); "
        f"INSERT INTO recovery_canary (run_id) VALUES ('{args.run_id}') ON CONFLICT DO NOTHING;",
    )  # fmt: skip

    backup = f"restore-check-{args.run_id.lower().replace('_', '-').replace('.', '-')}"
    k.apply(
        {
            "apiVersion": "postgresql.cnpg.io/v1",
            "kind": "Backup",
            "metadata": {"name": backup, "namespace": ns},
            "spec": {"cluster": {"name": cluster}, "method": "plugin", "pluginConfiguration": {"name": PLUGIN}},
        }
    )
    deadline = time.monotonic() + args.timeout
    while True:
        phase = k.run("get", "backup", backup, "-n", ns, "-o", "jsonpath={.status.phase}").strip()
        if phase == "completed":
            break
        if phase == "failed":
            return f"backup {backup} failed"
        if time.monotonic() >= deadline:
            return f"backup {backup} did not complete within {args.timeout:g}s (phase {phase or 'none'})"
        time.sleep(args.poll)

    k.apply({"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": restore_ns}})
    store = json.loads(k.run("get", "objectstore", args.object_store, "-n", ns, "-o", "json"))
    for name in sorted(secret_names(store.get("spec", {}))):
        k.apply(moved(json.loads(k.run("get", "secret", name, "-n", ns, "-o", "json")), restore_ns))
    k.apply(moved(store, restore_ns))

    spec: dict[str, Any] = {
        "instances": 1,
        "storage": {"size": args.storage},
        "bootstrap": {"recovery": {"source": cluster}},
        "externalClusters": [
            {
                "name": cluster,
                "plugin": {
                    "name": PLUGIN,
                    "parameters": {"barmanObjectName": args.object_store, "serverName": cluster},
                },
            }
        ],
    }
    if image:
        spec["imageName"] = image
    k.apply(
        {
            "apiVersion": "postgresql.cnpg.io/v1",
            "kind": "Cluster",
            "metadata": {"name": "restore-check", "namespace": restore_ns},
            "spec": spec,
        }
    )
    try:
        k.run(
            "wait",
            "cluster/restore-check",
            "-n",
            restore_ns,
            "--for=condition=Ready",
            f"--timeout={int(args.timeout)}s",
        )
    except StepFailed:
        return f"the restored cluster was not Ready within {args.timeout:g}s"

    got = k.run(
        "exec", "-n", restore_ns, "restore-check-1", "-c", "postgres", "--",
        "psql", "-d", args.database, "-tAc", f"SELECT run_id FROM recovery_canary WHERE run_id = '{args.run_id}'",
    ).strip()  # fmt: skip
    if got != args.run_id:
        return f"canary row {args.run_id} is missing from the restored cluster"
    return None


def write_junit(path: Path, failure: str | None) -> None:
    suite = ET.Element("testsuite", name="postgres-restore", tests="1", failures="1" if failure else "0")
    case = ET.SubElement(suite, "testcase", classname="recovery.restore", name=CASE)
    if failure:
        ET.SubElement(case, "failure", message=failure)
    root = ET.Element("testsuites")
    root.append(suite)
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run-id", required=True, help="Letters, digits, . _ - only; keys the canary row")
    parser.add_argument("--kubectl", default="kubectl")
    parser.add_argument("--namespace", default="fawkes")
    parser.add_argument("--cluster", default="db-shared-dev")
    parser.add_argument("--object-store", default="db-shared-backups")
    parser.add_argument("--database", default="app")
    parser.add_argument("--restore-namespace", default="restore-check")
    parser.add_argument("--storage", default="20Gi", help="Size of the restored cluster's volume")
    parser.add_argument("--timeout", type=float, default=1800, help="Seconds for the backup, and for the restore")
    parser.add_argument("--poll", type=float, default=15)
    parser.add_argument("--junit", type=Path)
    args = parser.parse_args(argv)
    if not RUN_ID.match(args.run_id):
        parser.error("--run-id may hold only letters, digits, '.', '_' and '-'")

    k = Kubectl(args.kubectl)
    try:
        failure = check(args, k)
    except StepFailed as exc:
        failure = str(exc)
    finally:
        k.run("delete", "namespace", args.restore_namespace, "--ignore-not-found", "--wait=false", check=False)

    print(f"FAIL: {CASE}: {failure}" if failure else f"PASS: {CASE}")
    if args.junit:
        write_junit(args.junit, failure)
    return 1 if failure else 0


if __name__ == "__main__":
    sys.exit(main())
