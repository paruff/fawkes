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
    [ -f "$FX/policy-forbidden" ] && { echo 'Error from server (Forbidden): clusterpolicies.kyverno.io is forbidden' >&2; exit 1; }
    [ -f "$FX/missing" ] && { echo "NotFound" >&2; exit 1; }
    cat "$FX/mode" ;;
  *"create --dry-run=server"*|*"create -n"*"--dry-run=server"*)
    cat > /dev/null
    cat "$FX/create.out" >&2
    exit "$(cat "$FX/create.rc")" ;;
  *"get policyreport"*)
    # Like kubectl on a refused list: an empty list on stdout, the error on stderr, exit 1.
    [ -f "$FX/report-forbidden" ] && { echo '{"apiVersion":"v1","items":[],"kind":"List"}'; echo 'Error from server (Forbidden): policyreports.wgpolicyk8s.io is forbidden' >&2; exit 1; }
    cat "$FX/report.json" ;;
esac
exit 0
"""

REPORT_CLEAN: dict[str, list] = {"items": []}


def report(result: str, kind: str = "Pod") -> dict:
    """A PolicyReport as Kyverno writes it: one per scanned object, scoped to that object's kind."""
    return {
        "items": [
            {
                "scope": {"kind": kind, "name": "python-fawkes-path-1"},
                "results": [{"policy": POLICY, "result": result, "resources": [{"name": "python-fawkes-path-1"}]}],
            }
        ]
    }


def run(
    tmp_path: Path,
    mode: str = "Audit",
    create_out: str = "",
    create_rc: int = 0,
    rep: dict | None = None,
    missing: bool = False,
    flags: tuple[str, ...] = (),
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
    for flag in flags:
        (fx / flag).write_text("")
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


def test_a_failed_report_for_a_replicaset_is_not_a_running_image(tmp_path: Path) -> None:
    # Argo Rollouts keeps scaled-down ReplicaSets as revision history; Kyverno keeps their reports.
    # Only a Pod report speaks for an image that is running.
    r = run(tmp_path, "Audit", WARN, rep=report("fail", kind="ReplicaSet"))
    assert r.returncode == 0, r.stdout
    assert "no failed results" in r.stdout


def test_registry_errors_in_the_report_are_a_warning_in_audit_and_a_failure_in_enforce(tmp_path: Path) -> None:
    assert run(tmp_path, "Audit", WARN, rep=report("error")).returncode == 0
    assert run(tmp_path, "Enforce", DENIED, 1, rep=report("error")).returncode == 1


PROBE_FORBIDDEN = (
    'Error from server (Forbidden): pods is forbidden: User "system:serviceaccount:fawkes:golden-path-verifier" '
    'cannot create resource "pods" in API group "" in the namespace "staging"\n'
)


def test_a_policy_the_account_may_not_read_is_reported_as_a_permission_not_a_missing_policy(tmp_path: Path) -> None:
    r = run(tmp_path, flags=("policy-forbidden",))
    assert r.returncode == 1
    assert "may not read ClusterPolicies" in r.stdout
    assert "not found" not in r.stdout


def test_a_refused_probe_fails_and_points_at_the_probe_role(tmp_path: Path) -> None:
    r = run(tmp_path, "Audit", PROBE_FORBIDDEN, 1)
    assert r.returncode == 1
    assert "admission-probe-rbac.yaml" in r.stdout
    assert "Registry readable" not in r.stdout


def test_unreadable_policy_reports_fail_instead_of_passing_with_no_results(tmp_path: Path) -> None:
    r = run(tmp_path, "Audit", WARN, flags=("report-forbidden",))
    assert r.returncode == 1
    assert "may not read PolicyReports" in r.stdout
    assert "syntax error" not in r.stdout + r.stderr


def test_the_verifier_role_reads_what_the_admission_plane_reads() -> None:
    rbac = (ROOT / "docs/runbooks/golden-path-verifier/read-rbac.yaml").read_text()
    assert 'apiGroups: ["kyverno.io"]\n    resources: ["clusterpolicies"]' in rbac
    assert 'apiGroups: ["wgpolicyk8s.io"]\n    resources: ["policyreports"]' in rbac
