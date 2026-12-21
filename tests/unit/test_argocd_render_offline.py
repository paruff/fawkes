"""argocd-validate renders charts from a local cache, so it passes with the network off (#2762).

scripts/render-all-applications.sh pulls each Application's chart once, at its pinned version,
into a cache outside the repo, and renders from the cached tarball after that. These tests run
the script in a copy of the repo layout with a stand-in `helm` that records its calls, fails
every pull while HELM_OFFLINE is set, and renders only a local tarball.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "render-all-applications.sh"

pytestmark = pytest.mark.skipif(not shutil.which("yq"), reason="needs yq")

FAKE_HELM = r"""#!/usr/bin/env bash
echo "$*" >> "$HELM_LOG"
case "$1" in
  pull)
    [[ -n "${HELM_OFFLINE:-}" ]] && { echo "network is off" >&2; exit 1; }
    ref="$2" version="" dest="."
    shift 2
    while [[ $# -gt 0 ]]; do
      case "$1" in
        --version) version="$2"; shift 2 ;;
        -d|--destination) dest="$2"; shift 2 ;;
        --repo) shift 2 ;;
        *) shift ;;
      esac
    done
    echo "chart" > "$dest/${ref##*/}-${version}.tgz"
    ;;
  template)
    [[ -f "$3" && "$3" == *.tgz ]] || { echo "not a local chart: $3" >&2; exit 1; }
    ;;
  repo)
    [[ -n "${HELM_OFFLINE:-}" ]] && exit 1
    ;;
esac
"""

HTTP_APP = """apiVersion: argoproj.io/v1alpha1
kind: Application
metadata: {name: demo}
spec:
  source:
    repoURL: https://charts.example.test
    chart: demo
    targetRevision: 1.2.3
    helm:
      valuesObject: {replicas: 2}
"""

OCI_APP = """apiVersion: argoproj.io/v1alpha1
kind: Application
metadata: {name: sealed}
spec:
  source:
    repoURL: oci://registry.example.test/charts/sealed
    chart: sealed
    targetRevision: 4.5.6
"""


def _repo(tmp_path: Path, apps: dict[str, str]) -> Path:
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    shutil.copy(SCRIPT, repo / "scripts" / SCRIPT.name)
    for name, text in apps.items():
        folder = repo / "platform" / "apps" / name
        folder.mkdir(parents=True)
        (folder / f"{name}-application.yaml").write_text(text)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    helm = bin_dir / "helm"
    helm.write_text(FAKE_HELM)
    helm.chmod(0o755)
    return repo


def _run(tmp_path: Path, repo: Path, offline: bool) -> subprocess.CompletedProcess:
    env = {
        **os.environ,
        "PATH": f"{tmp_path / 'bin'}:{os.environ['PATH']}",
        "HELM_LOG": str(tmp_path / "helm.log"),
        "FAWKES_CHART_CACHE": str(tmp_path / "cache"),
    }
    env.pop("HELM_OFFLINE", None)
    if offline:
        env["HELM_OFFLINE"] = "1"
    return subprocess.run([str(repo / "scripts" / SCRIPT.name)], capture_output=True, text=True, env=env, check=False)


def _calls(tmp_path: Path) -> list[str]:
    log = tmp_path / "helm.log"
    return log.read_text().splitlines() if log.exists() else []


def test_a_chart_is_pulled_once_into_the_cache(tmp_path):
    repo = _repo(tmp_path, {"demo": HTTP_APP})
    result = _run(tmp_path, repo, offline=False)
    assert result.returncode == 0, result.stdout + result.stderr
    cached = list((tmp_path / "cache").rglob("demo-1.2.3.tgz"))
    assert len(cached) == 1
    assert any(c.startswith("pull demo") and "--repo https://charts.example.test" in c for c in _calls(tmp_path))


def test_the_render_passes_offline_from_the_cache(tmp_path):
    repo = _repo(tmp_path, {"demo": HTTP_APP, "sealed": OCI_APP})
    assert _run(tmp_path, repo, offline=False).returncode == 0
    (tmp_path / "helm.log").unlink()
    result = _run(tmp_path, repo, offline=True)
    assert result.returncode == 0, result.stdout + result.stderr
    calls = _calls(tmp_path)
    assert not [c for c in calls if c.startswith(("pull", "repo"))], calls
    assert len([c for c in calls if c.startswith("template")]) == 2


def test_the_render_uses_the_application_values(tmp_path):
    repo = _repo(tmp_path, {"demo": HTTP_APP})
    assert _run(tmp_path, repo, offline=False).returncode == 0
    template = next(c for c in _calls(tmp_path) if c.startswith("template"))
    assert " -f " in f" {template} "


def test_an_oci_chart_is_pulled_by_its_full_reference(tmp_path):
    repo = _repo(tmp_path, {"sealed": OCI_APP})
    result = _run(tmp_path, repo, offline=False)
    assert result.returncode == 0, result.stdout + result.stderr
    assert any(c.startswith("pull oci://registry.example.test/charts/sealed --version 4.5.6") for c in _calls(tmp_path))
    assert list((tmp_path / "cache").rglob("sealed-4.5.6.tgz"))


def test_an_uncached_chart_fails_offline_and_names_it(tmp_path):
    repo = _repo(tmp_path, {"demo": HTTP_APP})
    result = _run(tmp_path, repo, offline=True)
    assert result.returncode == 1
    assert "demo" in result.stdout and "1.2.3" in result.stdout
