"""scripts/aks-image-findings.sh lists deployed images and their high or critical findings (#3054, AC-BETA-06)."""

import json
import os
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "aks-image-findings.sh"

FAKE_KUBECTL = """#!/bin/sh
# Records its arguments, then prints two pods' images, one repeated, one with an init container.
echo "$@" >> "$STUB_DIR/kubectl.args"
printf '%s\\n' "ghcr.io/a/clean:1" "ghcr.io/a/bad:2" "ghcr.io/a/clean:1" "ghcr.io/a/init:3"
"""

FAKE_TRIVY = """#!/bin/sh
# The last argument is the image. bad:2 has findings, broken:9 cannot be scanned.
echo "$@" >> "$STUB_DIR/trivy.args"
for last; do :; done
echo "$last" >> "$STUB_DIR/trivy.images"
case "$last" in
  *bad:2) cat "$STUB_DIR/bad.json" ;;
  *broken:9) echo "FATAL pull failed" >&2; exit 1 ;;
  *) echo '{"Results": []}' ;;
esac
"""

BAD = {
    "Results": [
        {
            "Vulnerabilities": [
                {"VulnerabilityID": "CVE-2026-0001", "Severity": "CRITICAL", "PkgName": "libfoo"},
                {"VulnerabilityID": "CVE-2026-0002", "Severity": "HIGH", "PkgName": "libbar"},
            ]
        }
    ]
}


def _stubs(tmp_path: Path, images: str | None = None) -> dict[str, str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in (("kubectl", FAKE_KUBECTL), ("trivy", FAKE_TRIVY)):
        path = bin_dir / name
        path.write_text(body)
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
    (tmp_path / "bad.json").write_text(json.dumps(BAD))
    env = dict(os.environ)
    env["PATH"] = f"{bin_dir}:{env['PATH']}"
    env["STUB_DIR"] = str(tmp_path)
    return env


def _run(tmp_path: Path, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(SCRIPT), *args], env=env or _stubs(tmp_path), capture_output=True, text=True, check=False
    )


def test_script_exists_and_is_strict() -> None:
    assert SCRIPT.exists(), "scripts/aks-image-findings.sh is missing"
    assert "set -euo pipefail" in SCRIPT.read_text()


def test_reports_each_finding_and_fails(tmp_path: Path) -> None:
    result = _run(tmp_path)
    assert result.returncode == 1, result.stderr
    assert "ghcr.io/a/bad:2" in result.stdout
    assert "CVE-2026-0001" in result.stdout and "CRITICAL" in result.stdout
    assert "CVE-2026-0002" in result.stdout and "HIGH" in result.stdout


def test_scans_each_image_once_and_uses_the_given_context(tmp_path: Path) -> None:
    env = _stubs(tmp_path)
    _run(tmp_path, "--context", "some-ctx", env=env)
    scanned = (tmp_path / "trivy.images").read_text().split()
    assert sorted(scanned) == ["ghcr.io/a/bad:2", "ghcr.io/a/clean:1", "ghcr.io/a/init:3"]
    assert "--context some-ctx" in (tmp_path / "kubectl.args").read_text()


def test_clean_cluster_prints_nothing_per_image_and_passes(tmp_path: Path) -> None:
    env = _stubs(tmp_path)
    (tmp_path / "bad.json").write_text('{"Results": []}')
    result = _run(tmp_path, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "CVE-" not in result.stdout
    assert "3 images" in result.stdout


def test_an_unscannable_image_is_an_error_not_a_pass(tmp_path: Path) -> None:
    env = _stubs(tmp_path)
    kubectl = tmp_path / "bin" / "kubectl"
    kubectl.write_text(FAKE_KUBECTL.replace("ghcr.io/a/init:3", "ghcr.io/a/broken:9"))
    (tmp_path / "bad.json").write_text('{"Results": []}')
    result = _run(tmp_path, env=env)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "ghcr.io/a/broken:9" in result.stderr


def test_scans_the_registry_image_not_a_local_copy(tmp_path: Path) -> None:
    """`--image-src remote` needs no Docker daemon and gives the same answer on any machine (#3054)."""
    _run(tmp_path)
    calls = (tmp_path / "trivy.args").read_text().splitlines()
    assert calls and all("--image-src remote" in call for call in calls)
