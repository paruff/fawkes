"""Release Please is gated on the AKS verification run, not on k3s-lan (#2954).

AKS proves Beta (owner decision), and the LAN gate has failed every night since 2026-12-07, so
PR #2482 merged without a tag. The gate is still strict: no release PR or tag on a red, missing
or older-than-36-hours run. The gating workflow's name is set in one place, because the gate
moves back to k3s-lan when AKS is retired.
"""

import json
import os
import shutil
import stat
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/release-please.yml"
GATE = "golden-path-verification.yml"
STEP = "Require a recent green gate run on main"


def _text() -> str:
    return WORKFLOW.read_text()


def _gate_step() -> dict:
    steps = yaml.safe_load(_text())["jobs"]["gate"]["steps"]
    return next(s for s in steps if s.get("name") == STEP)


def test_the_gating_workflow_is_named_exactly_once() -> None:
    assert _text().count(GATE) == 1


def test_the_lan_gate_no_longer_blocks_a_release() -> None:
    assert "release-gate-lan" not in _text()


def test_the_gate_reads_its_workflow_name_from_one_variable() -> None:
    env = yaml.safe_load(_text())["env"]
    assert env["GATE_WORKFLOW"] == GATE
    assert "$GATE_WORKFLOW" in _gate_step()["run"]


def test_the_release_job_still_waits_for_the_gate() -> None:
    assert yaml.safe_load(_text())["jobs"]["release-please"]["needs"] == "gate"


def _gnu_date() -> str | None:
    """The command that behaves like the runner's GNU `date`, or None (macOS has `gdate` with coreutils)."""
    for cmd in ("date", "gdate"):
        found = shutil.which(cmd)
        if found and subprocess.run([found, "-u", "-d", "@0"], capture_output=True, check=False).returncode == 0:
            return found
    return None


def _run_gate(tmp_path: Path, run: dict | None) -> subprocess.CompletedProcess:
    """Run the gate step's shell with a stub `gh` that returns `run` (or nothing)."""
    stub = tmp_path / "gh"
    stub.write_text('#!/usr/bin/env bash\n[ -z "$GH_STUB_JSON" ] || echo "$GH_STUB_JSON"\n')
    stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
    date = _gnu_date()
    if date and Path(date).name != "date":  # shim: the script calls `date`, the machine has `gdate`
        shim = tmp_path / "date"
        shim.write_text(f'#!/usr/bin/env bash\nexec "{date}" "$@"\n')
        shim.chmod(shim.stat().st_mode | stat.S_IEXEC)
    env = {
        **os.environ,
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "GH_STUB_JSON": json.dumps(run) if run else "",
        "GATE_WORKFLOW": GATE,
        "REPO": "paruff/fawkes",
    }
    return subprocess.run(
        ["bash", "-e", "-c", _gate_step()["run"]], env=env, capture_output=True, text=True, check=False
    )


def _ago(hours: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


@pytest.mark.skipif(
    shutil.which("bash") is None or _gnu_date() is None, reason="needs bash and GNU date, as on the runner"
)
@pytest.mark.parametrize(
    ("run", "passes"),
    [
        (None, False),
        ({"conclusion": "failure", "createdAt": _ago(1), "url": "u"}, False),
        ({"conclusion": "success", "createdAt": _ago(40), "url": "u"}, False),
        ({"conclusion": "success", "createdAt": _ago(2), "url": "u"}, True),
    ],
    ids=["no-run", "red", "stale-green", "fresh-green"],
)
def test_the_gate_passes_only_on_a_recent_green_run(tmp_path: Path, run: dict | None, passes: bool) -> None:
    done = _run_gate(tmp_path, run)
    assert (done.returncode == 0) is passes, done.stdout + done.stderr
