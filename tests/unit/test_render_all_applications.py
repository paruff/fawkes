"""render-all-applications.sh passes each Application's Helm values to helm.

Covers the valuesObject branch: history showed that reading only helm.values
silently rendered valuesObject-based Applications with empty values.
"""

from __future__ import annotations

import os
import stat
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "render-all-applications.sh"

FAKE_YQ = """#!/usr/bin/env python3
import re
import sys

import yaml

args = sys.argv[1:]
if args[0] == "-r":
    raw = True
    expr, path = args[1], args[2]
else:
    raw = False
    expr, path = args[0], args[1]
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
if [[ "$1" == "pull" ]]; then
  while [[ "$1" != "-d" ]]; do shift; done
  echo chart > "$2/demo-1.0.0.tgz"
  exit 0
fi
while [[ $# -gt 0 ]]; do
  if [[ "$1" == "-f" ]]; then
    cp "$2" "$FAKE_HELM_CAPTURE"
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


def _run(tmp_path: Path, helm_block: str) -> dict:
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    script = scripts / "render-all-applications.sh"
    script.write_text(SCRIPT.read_text())

    apps = tmp_path / "platform" / "apps"
    apps.mkdir(parents=True)
    (apps / "demo-application.yaml").write_text(APP_TEMPLATE.format(helm_block=helm_block))

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in (("yq", FAKE_YQ.replace("#!/usr/bin/env python3", f"#!{sys.executable}")), ("helm", FAKE_HELM)):
        tool = bin_dir / name
        tool.write_text(body)
        tool.chmod(tool.stat().st_mode | stat.S_IXUSR)

    log = tmp_path / "helm.log"
    capture = tmp_path / "captured-values.yaml"
    env = {
        **os.environ,
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "FAKE_HELM_LOG": str(log),
        "FAKE_HELM_CAPTURE": str(capture),
        "FAWKES_CHART_CACHE": str(tmp_path / "chart-cache"),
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
    assert capture.is_file(), "helm was not given a -f values file"
    values = yaml.safe_load(capture.read_text())
    assert isinstance(values, dict) and "apiVersion" not in values
    return values


def test_values_object_is_passed_to_helm(tmp_path: Path) -> None:
    assert _run(tmp_path, "      valuesObject:\n        marker: sentinel\n") == {"marker": "sentinel"}


def test_values_string_is_passed_to_helm(tmp_path: Path) -> None:
    assert _run(tmp_path, "      values: |\n        marker: string-sentinel\n") == {"marker": "string-sentinel"}
