"""tests/acceptance/member_journeys/security.py: the reused smoke test and the Security plane report. No cluster."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "tests" / "acceptance" / "member_journeys" / "security.py"
_spec = importlib.util.spec_from_file_location("security", MODULE)
assert _spec is not None and _spec.loader is not None
security = importlib.util.module_from_spec(_spec)
sys.modules["security"] = security
_spec.loader.exec_module(security)

REPORT = {
    "plane": "security",
    "results": [
        {"name": "Live Image Signature", "status": "PASS", "message": "cosign verified"},
        {"name": "No Placeholder Credentials", "status": "FAIL", "message": "CHANGE_ME in platform/apps/x.yaml"},
    ],
}


def test_the_reused_smoke_test_exists() -> None:
    path, name = security.EXTERNAL_SECRETS_SMOKE.split("::")
    assert f"def {name}(" in (ROOT / path).read_text()


def test_the_plane_names_the_checks_the_steps_read() -> None:
    plane = (ROOT / "scripts" / "validate-golden-path-security.sh").read_text()
    for name in ("Live Image Signature", "No Placeholder Credentials"):
        assert f'record_test "{name}"' in plane, name


def test_passed_reads_one_check() -> None:
    results = security.checks(REPORT)
    assert security.passed(results, "Live Image Signature") == (True, "cosign verified")
    assert security.passed(results, "No Placeholder Credentials") == (False, "CHANGE_ME in platform/apps/x.yaml")


def test_a_check_the_plane_did_not_run_fails() -> None:
    ok, message = security.passed(security.checks(REPORT), "Pods Ready")
    assert not ok
    assert "did not run" in message


def _fake_plane(tmp_path: Path, body: str) -> None:
    script = tmp_path / "scripts" / "validate-golden-path-security.sh"
    script.parent.mkdir(exist_ok=True)
    script.write_text(body)


def test_security_plane_reads_the_report_this_run_wrote(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    reports = tmp_path / "reports"
    reports.mkdir()
    old = {"results": [{"name": "Live Image Signature", "status": "PASS"}]}
    (reports / "golden-path-security-java-fawkes-path-validation-20261201-000000.json").write_text(json.dumps(old))
    new = {"results": [{"name": "Live Image Signature", "status": "FAIL", "message": "$GOLDEN_PATH_SERVICE"}]}
    _fake_plane(
        tmp_path,
        "echo '" + json.dumps(new) + '\' | sed "s/\\$GOLDEN_PATH_SERVICE/$GOLDEN_PATH_SERVICE in $WORKLOAD_NAMESPACE/" '
        "> reports/golden-path-security-$GOLDEN_PATH_SERVICE-validation-20261221-030000.json; exit 1\n",
    )
    monkeypatch.setattr(security, "ROOT", tmp_path)
    results = security.security_plane("java-fawkes-path", "prod")
    assert security.passed(results, "Live Image Signature") == (False, "java-fawkes-path in prod")


def test_a_plane_that_wrote_no_report_is_an_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_plane(tmp_path, "echo no cluster; exit 1\n")
    monkeypatch.setattr(security, "ROOT", tmp_path)
    with pytest.raises(RuntimeError, match="no report"):
        security.security_plane("python-fawkes-path", "staging")
