"""scripts/check-postgres-restore.py proves a Postgres backup restores with data written before it (#3486, task 4).

Each test runs the script with a fake kubectl that records every call and answers like a cluster would.
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check-postgres-restore.py"

FAKE_KUBECTL = r"""#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
stdin = sys.stdin.read() if not sys.stdin.isatty() else ""
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({"args": args, "stdin": stdin}) + "\n")
mode = os.environ["FAKE_MODE"]
joined = " ".join(args)
if args[:2] == ["get", "backup"]:
    print("failed" if mode == "backup-fails" else "completed", end="")
elif args[:1] == ["wait"]:
    sys.exit(1 if mode == "restore-not-ready" else 0)
elif args[:1] == ["exec"] and "restore-check-1" in args:
    run_id = os.environ["FAKE_RUN_ID"]
    print("" if mode == "row-missing" else run_id)
elif args[:2] == ["get", "objectstore"]:
    print(json.dumps({"apiVersion": "barmancloud.cnpg.io/v1", "kind": "ObjectStore",
                      "metadata": {"name": "db-shared-backups", "namespace": "fawkes", "uid": "u1",
                                   "resourceVersion": "7"},
                      "spec": {"configuration": {"destinationPath": "https://example.invalid/backups",
                                                 "azureCredentials": {"connectionString": {"name": "backup-store", "key": "cs"}}}}}))
elif args[:2] == ["get", "secret"]:
    print(json.dumps({"apiVersion": "v1", "kind": "Secret",
                      "metadata": {"name": "backup-store", "namespace": "fawkes", "uid": "u2"},
                      "data": {"cs": "eA=="}}))
sys.exit(0)
"""


def _run(tmp: Path, mode: str) -> tuple[subprocess.CompletedProcess[str], list[dict], Path]:
    kubectl = tmp / "kubectl"
    kubectl.write_text(FAKE_KUBECTL)
    kubectl.chmod(kubectl.stat().st_mode | stat.S_IEXEC)
    log = tmp / "calls.jsonl"
    junit = tmp / "restore.xml"
    env = {**os.environ, "FAKE_LOG": str(log), "FAKE_MODE": mode, "FAKE_RUN_ID": "run-42"}
    args = [
        sys.executable, str(SCRIPT),
        "--kubectl", str(kubectl),
        "--run-id", "run-42",
        "--timeout", "2",
        "--poll", "0.01",
        "--junit", str(junit),
    ]  # fmt: skip
    run = subprocess.run(args, capture_output=True, text=True, check=False, env=env, timeout=30)
    calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    return run, calls, junit


def _passed(junit: Path) -> bool:
    case = ET.parse(junit).getroot().find(".//testcase")
    assert case is not None
    assert case.get("name") == "row written before the backup is readable after the restore"
    return case.find("failure") is None


def _index(calls: list[dict], pred) -> int:
    return next(i for i, c in enumerate(calls) if pred(c))


def test_restored_row_passes_and_cleans_up(tmp_path: Path) -> None:
    run, calls, junit = _run(tmp_path, "ok")
    assert run.returncode == 0, run.stdout + run.stderr
    assert _passed(junit)

    write = _index(calls, lambda c: c["args"][:1] == ["exec"] and "db-shared-dev-1" in c["args"])
    backup = _index(calls, lambda c: c["args"][:1] == ["apply"] and '"Backup"' in c["stdin"])
    restore = _index(calls, lambda c: c["args"][:1] == ["exec"] and "restore-check-1" in c["args"])
    assert write < backup < restore  # the row is written before the backup is taken
    assert "run-42" in " ".join(calls[write]["args"])

    applied = [json.loads(c["stdin"]) for c in calls if c["args"][:1] == ["apply"]]
    kinds = [a["kind"] for a in applied]
    assert kinds == ["Backup", "Namespace", "Secret", "ObjectStore", "Cluster"]
    for obj in applied[2:]:
        assert obj["metadata"]["namespace"] == "restore-check"
        assert "uid" not in obj["metadata"] and "resourceVersion" not in obj["metadata"]
    cluster = applied[-1]
    assert cluster["spec"]["bootstrap"]["recovery"]["source"] == "db-shared-dev"
    source = cluster["spec"]["externalClusters"][0]
    assert source["plugin"]["parameters"] == {"barmanObjectName": "db-shared-backups", "serverName": "db-shared-dev"}
    assert applied[0]["spec"]["method"] == "plugin"

    assert calls[-1]["args"][:3] == ["delete", "namespace", "restore-check"]


def test_nothing_touches_the_live_cluster_but_the_canary_and_backup(tmp_path: Path) -> None:
    _, calls, _ = _run(tmp_path, "ok")
    assert calls
    for c in calls:
        a = c["args"]
        if a[:1] in (["delete"], ["patch"], ["replace"], ["edit"]):
            assert "restore-check" in a, a
        if a[:1] == ["exec"] and "db-shared-dev-1" in a:
            sql = a[-1]
            assert "DROP" not in sql.upper() and "DELETE" not in sql.upper() and "TRUNCATE" not in sql.upper()


@pytest.mark.parametrize("mode", ["row-missing", "restore-not-ready", "backup-fails"])
def test_failures_fail_the_check_and_still_clean_up(tmp_path: Path, mode: str) -> None:
    run, calls, junit = _run(tmp_path, mode)
    assert run.returncode == 1, run.stdout
    assert not _passed(junit)
    if mode != "backup-fails":
        assert calls[-1]["args"][:3] == ["delete", "namespace", "restore-check"]
    else:
        assert not any(c["args"][:1] == ["apply"] and '"Cluster"' in c["stdin"] for c in calls)
