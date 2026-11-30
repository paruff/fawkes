"""The golden path signs each image and attaches an SBOM before promoting it (#1804, #1808)."""

from pathlib import Path

import yaml

PIPELINE = Path(__file__).resolve().parents[2] / "platform/apps/tekton/golden-path-pipeline.yaml"


def tasks() -> dict:
    """The Pipeline's tasks by name."""
    docs = yaml.safe_load_all(PIPELINE.read_text())
    pipeline = next(d for d in docs if d and d["kind"] == "Pipeline")
    return {t["name"]: t for t in pipeline["spec"]["tasks"]}


def test_nothing_is_promoted_before_it_is_signed() -> None:
    """Signing follows the scan, and promotion follows signing."""
    assert tasks()["sign-and-sbom"]["runAfter"] == ["scan-image"]
    assert tasks()["gitops-promote"]["runAfter"] == ["sign-and-sbom"]


def test_what_is_signed_is_the_digest_that_was_built() -> None:
    """A tag can move; the digest kaniko pushed cannot."""
    build = tasks()["build-and-push"]["taskSpec"]
    assert "--digest-file=$(results.digest.path)" in build["steps"][0]["args"]
    # The scan must see the same bytes as the signature, or a moved tag gets signed unscanned.
    for name in ("scan-image", "sign-and-sbom"):
        params = {p["name"]: p["value"] for p in tasks()[name]["params"]}
        assert params["image"] == "$(params.image-name)@$(tasks.build-and-push.results.digest)"


def test_sbom_is_generated_then_signed_and_attested() -> None:
    """The three steps use the mounted key and keep digests out of the public log."""
    steps = {s["name"]: s for s in tasks()["sign-and-sbom"]["taskSpec"]["steps"]}
    assert list(steps) == ["sbom", "sign", "attest"]
    assert "cyclonedx" in steps["sbom"]["args"]
    for name in ("sign", "attest"):
        args = steps[name]["args"]
        assert args[0] == name
        assert "env://COSIGN_PRIVATE_KEY" in args
        assert "--tlog-upload=false" in args
        refs = {e["name"]: e["valueFrom"]["secretKeyRef"] for e in steps[name]["env"] if "valueFrom" in e}
        assert refs["COSIGN_PRIVATE_KEY"] == {"name": "cosign-signing-key", "key": "cosign.key"}
        assert refs["COSIGN_PASSWORD"] == {"name": "cosign-signing-key", "key": "cosign.password"}
