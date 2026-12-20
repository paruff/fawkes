"""Tekton's shell image must run as a non-root user (#3116, #3218 revert).

The vendored Tekton release turns on `set-security-context`, which gives the containers Tekton
injects, such as `place-scripts`, `runAsNonRoot: true`. #3218 swapped the shell image for Docker's
official busybox, which runs as root, so Kubernetes refused every TaskRun pod that has a `script:`
("container has runAsNonRoot and image will run as root", fawkes-dev-aks, 2026-12-17). Until an
image with a numeric non-root user is chosen, the controller keeps upstream's shell image.
"""

from pathlib import Path

import yaml

TEKTON = Path(__file__).resolve().parents[2] / "platform/apps/tekton"
UPSTREAM_SHELL = "cgr.dev/chainguard/busybox@sha256:19f02276bf8dbdd62f069b922f10c65262cc34b710eea26ff928129a736be791"
ROOT_IMAGES = ("docker.io/library/busybox", "busybox@", "busybox:")


def _vendored_docs() -> list:
    resources = yaml.safe_load((TEKTON / "kustomization.yaml").read_text())["resources"]
    pipeline = next(TEKTON / r for r in resources if r.startswith("upstream/pipeline-"))
    return [d for d in yaml.safe_load_all(pipeline.read_text()) if d]


def test_vendored_release_sets_a_security_context_on_injected_containers() -> None:
    flags = next(
        d for d in _vendored_docs() if d.get("kind") == "ConfigMap" and d["metadata"]["name"] == "feature-flags"
    )
    assert flags["data"]["set-security-context"] == "true"


def test_vendored_controller_uses_upstreams_non_root_shell_image() -> None:
    deploy = next(
        d
        for d in _vendored_docs()
        if d.get("kind") == "Deployment" and d["metadata"]["name"] == "tekton-pipelines-controller"
    )
    args = deploy["spec"]["template"]["spec"]["containers"][0]["args"]
    assert args[args.index("-shell-image") + 1] == UPSTREAM_SHELL


def test_no_patch_swaps_in_a_shell_image_that_runs_as_root() -> None:
    text = (TEKTON / "kustomization.yaml").read_text()
    for image in ROOT_IMAGES:
        assert image not in text, f"{image} runs as root; set-security-context makes Tekton refuse it"
