"""Tekton's shell image is a current, pinned busybox, not upstream's 2022 digest (#3116, #3054, AC-BETA-06).

Tekton Pipelines v1.18.0 (and v1.19.0) start every TaskRun's script setup with
cgr.dev/chainguard/busybox pinned "as of April 14 2022", which carried 65 high or critical
findings on fawkes-dev-aks (4 critical, 2026-12-15). The vendored release stays untouched; a
kustomize patch swaps the controller's -shell-image argument, and fails to apply if a new
release moves that argument.
"""

import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

TEKTON = Path(__file__).resolve().parents[2] / "platform/apps/tekton"
SHELL_IMAGE = "docker.io/library/busybox@sha256:850f8d5ddea5167d5818f023fbbf809d9dcffc9d3c844e597e26b27b401ab7d5"
OLD = "cgr.dev/chainguard/busybox@sha256:19f02276bf8dbdd62f069b922f10c65262cc34b710eea26ff928129a736be791"


def _controller_args(docs) -> list[str]:
    deploy = next(
        d
        for d in docs
        if d and d.get("kind") == "Deployment" and d["metadata"]["name"] == "tekton-pipelines-controller"
    )
    return deploy["spec"]["template"]["spec"]["containers"][0]["args"]


def _shell_patch() -> list[dict]:
    patches = yaml.safe_load((TEKTON / "kustomization.yaml").read_text())["patches"]
    hits = [p for p in patches if p.get("target", {}).get("name") == "tekton-pipelines-controller"]
    assert len(hits) == 1, "one patch on the controller Deployment"
    return yaml.safe_load(hits[0]["patch"])


def test_patch_checks_the_argument_before_replacing_it() -> None:
    ops = _shell_patch()
    assert ops[0] == {"op": "test", "path": "/spec/template/spec/containers/0/args/8", "value": "-shell-image"}
    assert ops[1] == {"op": "test", "path": "/spec/template/spec/containers/0/args/9", "value": OLD}
    assert ops[2] == {"op": "replace", "path": "/spec/template/spec/containers/0/args/9", "value": SHELL_IMAGE}


def test_patch_indexes_match_the_vendored_release() -> None:
    resources = yaml.safe_load((TEKTON / "kustomization.yaml").read_text())["resources"]
    pipeline = next(TEKTON / r for r in resources if r.startswith("upstream/pipeline-"))
    args = _controller_args(yaml.safe_load_all(pipeline.read_text()))
    assert args[8:10] == ["-shell-image", OLD]


@pytest.mark.skipif(not shutil.which("kubectl"), reason="kubectl renders the kustomization")
def test_rendered_controller_uses_the_new_shell_image() -> None:
    rendered = subprocess.run(["kubectl", "kustomize", str(TEKTON)], capture_output=True, text=True, check=True).stdout
    args = _controller_args(yaml.safe_load_all(rendered))
    assert args[args.index("-shell-image") + 1] == SHELL_IMAGE
