"""The kubeconform hook validates from a local schema cache, so it passes with the network off (#2762).

scripts/kubeconform-offline.sh fetches each schema the manifests need, for the cluster's pinned
Kubernetes version, into a cache outside the repo, once. Later runs read only the cache. These tests
fill a cache by hand and point every proxy at a closed port, so any download attempt fails.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "kubeconform-offline.sh"
OFFLINE = {"HTTPS_PROXY": "http://127.0.0.1:9", "https_proxy": "http://127.0.0.1:9"}
CONFIGMAP_SCHEMA = {
    "type": "object",
    "properties": {
        "apiVersion": {"type": "string"},
        "kind": {"type": "string"},
        "metadata": {"type": "object"},
        "data": {"type": "object", "additionalProperties": {"type": "string"}},
    },
    "additionalProperties": False,
}

pytestmark = pytest.mark.skipif(
    not all(shutil.which(t) for t in ("kubeconform", "jq")), reason="needs kubeconform and jq"
)


def _pinned_version() -> str:
    text = (ROOT / "infra" / "azure" / "variables.tf").read_text()
    block = text[text.index('variable "kubernetes_version"') :]
    match = re.search(r'default\s*=\s*"([0-9.]+)"', block)
    assert match, "no kubernetes_version default in infra/azure/variables.tf"
    return match.group(1)


def _run(tmp_path: Path, manifest: str, fill: dict[str, object]) -> subprocess.CompletedProcess:
    cache = tmp_path / "cache"
    schemas = cache / f"v{_pinned_version()}-standalone-strict"
    schemas.mkdir(parents=True)
    for name, content in fill.items():
        (schemas / name).write_text(json.dumps(content) if content is not None else "")
    target = tmp_path / "manifest.yaml"
    target.write_text(manifest)
    env = {**os.environ, **OFFLINE, "FAWKES_SCHEMA_CACHE": str(cache)}
    return subprocess.run([str(SCRIPT), str(target)], capture_output=True, text=True, env=env, cwd=ROOT, check=False)


VALID = "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: a}\ndata: {k: v}\n"
APP = "apiVersion: argoproj.io/v1alpha1\nkind: Application\nmetadata: {name: b}\nspec: {}\n"


def test_a_valid_manifest_passes_offline_from_the_cache(tmp_path):
    result = _run(tmp_path, VALID, {"configmap-v1.json": CONFIGMAP_SCHEMA})
    assert result.returncode == 0, result.stdout + result.stderr


def test_an_invalid_manifest_still_fails_offline(tmp_path):
    bad = VALID.replace("data: {k: v}", "data: {k: v}\nunknownField: 1")
    result = _run(tmp_path, bad, {"configmap-v1.json": CONFIGMAP_SCHEMA})
    assert result.returncode == 1
    assert "unknownField" in result.stdout + result.stderr


def test_a_kind_with_no_published_schema_is_skipped_offline(tmp_path):
    # The cache records a 404 (a CRD such as an Argo CD Application) so offline runs don't retry it.
    result = _run(tmp_path, APP, {"application-argoproj-v1alpha1.json.missing": None})
    assert result.returncode == 0, result.stdout + result.stderr


def test_an_unfilled_cache_offline_fails_and_says_why(tmp_path):
    result = _run(tmp_path, VALID, {})
    assert result.returncode != 0
    assert "configmap-v1.json" in result.stderr


def test_the_hook_uses_the_script():
    config = (ROOT / ".pre-commit-config.yaml").read_text()
    hook = config[config.index("- id: kubeval") : config.index("- id: kustomize-validate")]
    assert "scripts/kubeconform-offline.sh" in hook
    assert "raw.githubusercontent" not in hook
