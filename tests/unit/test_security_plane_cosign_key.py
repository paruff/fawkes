"""The security plane verifies images the way the pipeline signs them (#2352).

The Tekton pipeline signs with a key and `--tlog-upload=false`, so the plane must verify
against that public key and skip the transparency log. It used to look for a keyless
GitHub OIDC identity, which can never match.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUBKEY = ROOT / "platform" / "apps" / "tekton" / "cosign.pub"
SCRIPT = ROOT / "scripts" / "validate-golden-path-security.sh"


def test_the_signing_public_key_is_committed_and_is_only_a_public_key() -> None:
    text = PUBKEY.read_text()
    assert "BEGIN PUBLIC KEY" in text
    assert "PRIVATE" not in text


def test_the_plane_verifies_with_the_key_and_ignores_the_transparency_log() -> None:
    text = SCRIPT.read_text()
    assert 'cosign verify --key "$pubkey" --insecure-ignore-tlog=true' in text


def test_the_plane_accepts_a_signature_in_either_bundle_format() -> None:
    # Images signed before #3404 carry cosign 3's new bundle; later ones carry the legacy .sig tag
    # that Kyverno 1.19 reads. cosign 3 verifies only one format per call, so the plane tries both.
    text = SCRIPT.read_text()
    assert '--new-bundle-format=true "$live_image"' in text
    assert '--new-bundle-format=false "$live_image"' in text
