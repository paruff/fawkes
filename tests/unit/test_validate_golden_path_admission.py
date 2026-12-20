"""scripts/validate-golden-path-admission.sh against a stub kubectl (#3058, AC-BETA-06)."""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/validate-golden-path-admission.sh"
POLICY = "verify-golden-path-images"

KUBECTL = r"""#!/usr/bin/env bash
a="$*"
case "$a" in
  *"get clusterpolicy"*)
    [ -f "$FX/missing" ] && { echo "NotFound" >&2; exit 1; }
    cat "$FX/mode" ;;
  *"create --dry-run=server"*|*"create -n"*"--dry-run=server"*)
    cat > /dev/null
    cat "$FX/create.out" >&2
    exit "$(cat "$FX/create.rc")" ;;
  *"get policyreport"*) cat "$FX/report.json" ;;
esac
exit 0
"""

REPORT_CLEAN: dict[str, list] = {"items": []}


def report(result: str) -> dict:
    return {
        "items": [{"results": [{"policy": POLICY, "result": result, "resources": [{"name": "python-fawkes-path-1"}]}]}]
    }


def run(
    tmp_path: Path,
    mode: str = "Audit",
    create_out: str = "",
    create_rc: int = 0,
    rep: dict | None = None,
    missing: bool = False,
) -> subprocess.CompletedProcess[str]:
    tmp_path = Path(tempfile.mkdtemp(dir=tmp_path))
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    k = bin_dir / "kubectl"
    k.write_text(KUBECTL)
    k.chmod(k.stat().st_mode | stat.S_IEXEC)
    fx = tmp_path / "fx"
    fx.mkdir()
    (fx / "mode").write_text(mode)
    (fx / "create.out").write_text(create_out)
    (fx / "create.rc").write_text(str(create_rc))
    (fx / "report.json").write_text(json.dumps(rep or REPORT_CLEAN))
    if missing:
        (fx / "missing").write_text("")
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "FX": str(fx)}
    return subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True, cwd=tmp_path, env=env, check=False)


pytestmark = pytest.mark.skipif(shutil.which("jq") is None, reason="jq missing")

WARN = f"Warning: policy {POLICY}.verify-cosign-signature: failed to verify image ghcr.io/paruff/x:v0: no signatures found\n"
DENIED = f'Error from server: admission webhook "validate.kyverno.svc-fail" denied the request:\n\nresource Pod/staging/x was blocked: {POLICY}\n'


def test_audit_mode_that_reports_the_unsigned_image_passes(tmp_path: Path) -> None:
    r = run(tmp_path, "Audit", WARN)
    assert r.returncode == 0, r.stdout[-1500:]


def test_a_missing_policy_fails(tmp_path: Path) -> None:
    assert run(tmp_path, missing=True).returncode == 1


def test_audit_mode_that_says_nothing_about_an_unsigned_image_fails(tmp_path: Path) -> None:
    assert run(tmp_path, "Audit", "").returncode == 1


def test_enforce_mode_must_deny_the_unsigned_image_and_name_the_policy(tmp_path: Path) -> None:
    assert run(tmp_path, "Enforce", DENIED, 1).returncode == 0
    assert run(tmp_path, "Enforce", WARN, 0).returncode == 1


def test_a_failed_golden_path_image_in_the_policy_report_fails(tmp_path: Path) -> None:
    assert run(tmp_path, "Audit", WARN, rep=report("fail")).returncode == 1


def test_registry_errors_in_the_report_are_a_warning_in_audit_and_a_failure_in_enforce(tmp_path: Path) -> None:
    assert run(tmp_path, "Audit", WARN, rep=report("error")).returncode == 0
    assert run(tmp_path, "Enforce", DENIED, 1, rep=report("error")).returncode == 1
