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
    """A tag can move; the digest that was pushed cannot."""
    build = tasks()["build-and-push"]["taskSpec"]
    assert [r["name"] for r in build["results"]] == ["digest"]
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


def test_the_scan_reads_registry_credentials_like_the_sbom_step() -> None:
    """A new ghcr package is private, so Trivy needs the same credentials as the SBOM step (#2601, option 2)."""
    for name in ("scan-image", "sign-and-sbom"):
        task = tasks()[name]
        assert {"name": "dockerconfig", "workspace": "dockerconfig"} in task["workspaces"], name
        assert {"name": "dockerconfig", "optional": True} in task["taskSpec"]["workspaces"], name
    scan = {s["name"]: s for s in tasks()["scan-image"]["taskSpec"]["steps"]}["trivy-scan"]
    assert {"name": "DOCKER_CONFIG", "value": "$(workspaces.dockerconfig.path)"} in scan["env"]


def test_the_signature_is_written_where_kyverno_reads_it() -> None:
    """Kyverno 1.19 keys attestors read the .sig tag, not cosign 3's bundle referrers (#3058).

    With the default bundle format the admission policy reported "no signatures found" for
    ghcr.io/paruff/python-fawkes-path:4b153b5, which the security plane's cosign verify accepts.
    """
    steps = {s["name"]: s for s in tasks()["sign-and-sbom"]["taskSpec"]["steps"]}
    assert "--new-bundle-format=false" in steps["sign"]["args"]
