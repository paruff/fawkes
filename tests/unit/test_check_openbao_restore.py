"""scripts/check-openbao-restore.py proves an OpenBao backup restores with a secret written before it (#3486, task 4).

Each test runs the script with a fake kubectl that records every call and answers like a cluster would.
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check-openbao-restore.py"

FAKE_KUBECTL = r"""#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
context = None
if args[:1] == ["--context"]:
    context, args = args[1], args[2:]
stdin = sys.stdin.read() if not sys.stdin.isatty() else ""
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({"context": context, "args": args, "stdin": stdin}) + "\n")
mode = os.environ["FAKE_MODE"]
if args[:1] == ["create"] and "token" in args:
    print("jwt-for-" + args[2])
elif args[:1] == ["wait"] and any(a.startswith("job/") for a in args):
    sys.exit(1 if mode == "backup-fails" else 0)
elif args[:1] == ["logs"]:
    print("uploaded openbao/20261223T013000Z.tar.gz")
elif args[:2] == ["get", "objectstore"]:
    print("https://acct.blob.core.windows.net/aks", end="")
elif args[:2] == ["get", "pod"]:
    print("quay.io/openbao/openbao:2.7.3", end="")
elif args[:1] == ["exec"] and "openbao-restore-check" in args:
    script = args[-1]
    if "bao status" in script:
        sys.exit(1 if mode == "stays-sealed" else 0)
    if "kv get" in script:
        print("" if mode == "secret-missing" else os.environ["FAKE_RUN_ID"])
sys.exit(0)
"""


def _run(tmp: Path, mode: str) -> tuple[subprocess.CompletedProcess[str], list[dict]]:
    fake = tmp / "kubectl"
    fake.write_text(FAKE_KUBECTL)
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    log = tmp / "log"
    env = {**os.environ, "FAKE_LOG": str(log), "FAKE_MODE": mode, "FAKE_RUN_ID": "run-7"}
    proc = subprocess.run(
        [
            *[sys.executable, str(SCRIPT), "--context", "k3s-lan", "--run-id", "run-7"],
            *["--kubectl", str(fake), "--poll", "0", "--tries", "2"],
        ],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    return proc, [json.loads(line) for line in log.read_text().splitlines()]


def _index(calls: list[dict], pred) -> int:
    return next(i for i, c in enumerate(calls) if pred(c))


def test_passes_when_the_canary_comes_back_from_the_restored_copy(tmp_path: Path) -> None:
    proc, calls = _run(tmp_path, "ok")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "PASS" in proc.stdout
    write = _index(
        calls, lambda c: c["args"][:1] == ["exec"] and "openbao-0" in c["args"] and "kv put" in c["args"][-1]
    )
    backup = _index(calls, lambda c: c["args"][:2] == ["create", "job"])
    restore = _index(calls, lambda c: c["args"][:2] == ["apply", "-f"] and '"kind": "Pod"' in c["stdin"])
    assert write < backup < restore
    assert "run-7" in calls[write]["stdin"]
    pod = json.loads(calls[restore]["stdin"])
    assert pod["metadata"] == {"name": "openbao-restore-check", "namespace": "openbao"}
    init_env = {e["name"]: e.get("value") for e in pod["spec"]["initContainers"][0]["env"]}
    assert init_env["CONTAINER"] == "aks"
    assert init_env["BLOB"] == "openbao/20261223T013000Z.tar.gz"
    # The azure-cli image has bsdtar but no tar (#3486).
    assert pod["spec"]["initContainers"][0]["args"][0].endswith("&& bsdtar -xzf /tmp/openbao.tar.gz -C /openbao/data")
    assert pod["spec"]["containers"][0]["image"] == "quay.io/openbao/openbao:2.7.3"
    # The key's Secret volume belongs to root; without fsGroup, user 100 can't read it (AKS run, 2026-12-25).
    assert pod["spec"]["securityContext"]["fsGroup"] == pod["spec"]["securityContext"]["runAsGroup"] == 1000
    deleted = {tuple(c["args"][:3]) for c in calls if c["args"][:1] == ["delete"]}
    assert {("delete", "pod", "openbao-restore-check"), ("delete", "job", "openbao-backup-check-run-7")} <= deleted


@pytest.mark.parametrize("mode", ["ok", "backup-fails", "stays-sealed"])
def test_every_kubectl_call_names_the_cluster(tmp_path: Path, mode: str) -> None:
    _, calls = _run(tmp_path, mode)
    assert {c["context"] for c in calls} == {"k3s-lan"}


# kubectl reads an empty --context as the current one, so an unset variable must not get through.
@pytest.mark.parametrize("context", [[], ["--context", ""], ["--context", " "]])
def test_refuses_to_run_without_a_cluster(tmp_path: Path, context: list[str]) -> None:
    called = tmp_path / "called"
    fake = tmp_path / "kubectl"
    fake.write_text(f"#!/bin/sh\ntouch '{called}'\n")
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), *context, "--run-id", "run-7", "--kubectl", str(fake), "--tries", "1"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 2, proc.stdout + proc.stderr
    assert "--context" in proc.stderr
    assert not called.exists()


def test_jwt_goes_only_on_stdin(tmp_path: Path) -> None:
    _, calls = _run(tmp_path, "ok")
    for c in calls:
        assert not any("jwt-for-" in a for a in c["args"]), c["args"]


@pytest.mark.parametrize(
    ("mode", "reason"),
    [
        ("backup-fails", "backup job"),
        ("stays-sealed", "unseal"),
        ("secret-missing", "canary"),
    ],
)
def test_fails_and_cleans_up(tmp_path: Path, mode: str, reason: str) -> None:
    proc, calls = _run(tmp_path, mode)
    assert proc.returncode == 1
    assert "FAIL" in proc.stdout and reason in proc.stdout
    assert any(c["args"][:3] == ["delete", "pod", "openbao-restore-check"] for c in calls)


def test_rejects_a_run_id_that_could_break_out_of_the_command(tmp_path: Path) -> None:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--context", "k3s-lan", "--run-id", "x'; rm -rf /", "--kubectl", "false"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 2
    assert "--run-id may hold only" in proc.stderr
