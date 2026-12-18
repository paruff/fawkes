"""render-all-applications.sh passes each Application's Helm values to helm.

Covers the valuesObject branch: history showed that reading only helm.values
silently rendered valuesObject-based Applications with empty values.
"""

from __future__ import annotations

import os
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "render-all-applications.sh"

FAKE_YQ = """#!/usr/bin/env python3
import re
import sys

import yaml

raw = sys.argv[1] == "-r"
expr = sys.argv[2]
path = sys.argv[-1]
value = yaml.safe_load(open(path))
keys = {
    "spec",
    "source",
    "helm",
    "values",
    "valuesObject",
    "repoURL",
    "chart",
    "targetRevision",
    "path",
}
for key in re.findall(r"[A-Za-z0-9_]+", expr.replace("//", " ")):
    if key in keys:
        value = value.get(key) if isinstance(value, dict) else None
if value is None:
    value = {} if "valuesObject" in expr else ""
if raw:
    print(value)
else:
    print(yaml.safe_dump(value, sort_keys=False).rstrip())
"""

FAKE_HELM = """#!/usr/bin/env bash
set -euo pipefail
printf '%s\\n' "$*" >> "$FAKE_HELM_LOG"
while [[ $# -gt 0 ]]; do
  if [[ "$1" == "-f" ]]; then
    cat "$2" >> "$FAKE_HELM_LOG"
    shift
  fi
  shift
done
exit 0
"""

APP_TEMPLATE = """apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: demo
spec:
  source:
    repoURL: oci://registry.example.test/charts/demo
    chart: demo
    targetRevision: 1.0.0
    helm:
{helm_block}
"""


def _run(tmp_path: Path, helm_block: str) -> str:
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    script = scripts / "render-all-applications.sh"
    script.write_text(SCRIPT.read_text())

    apps = tmp_path / "platform" / "apps"
    apps.mkdir(parents=True)
    (apps / "demo-application.yaml").write_text(APP_TEMPLATE.format(helm_block=helm_block))

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in (("yq", FAKE_YQ), ("helm", FAKE_HELM)):
        tool = bin_dir / name
        tool.write_text(body)
        tool.chmod(tool.stat().st_mode | stat.S_IXUSR)

    log = tmp_path / "helm.log"
    env = {
        **os.environ,
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "FAKE_HELM_LOG": str(log),
    }
    result = subprocess.run(
        ["bash", str(script)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return log.read_text()


def test_values_object_is_passed_to_helm(tmp_path: Path) -> None:
    log = _run(tmp_path, "      valuesObject:\n        marker: sentinel\n")
    assert "sentinel" in log


def test_values_string_is_passed_to_helm(tmp_path: Path) -> None:
    log = _run(tmp_path, "      values: |\n        marker: string-sentinel\n")
    assert "string-sentinel" in log
