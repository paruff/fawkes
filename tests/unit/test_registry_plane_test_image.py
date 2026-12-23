"""The registry plane pushes a pinned busybox by default (#3601).

Trivy reads no OS packages in busybox's static image, so there's no CVE count to compare: it moves to busybox's
latest release, 1.38.0.
"""

from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "validate-plane-registry.sh"


def test_the_registry_plane_pushes_busybox_1_38_0_by_default() -> None:
    assert 'TEST_IMAGE="${TEST_IMAGE:-busybox:1.38.0}"' in SCRIPT.read_text()
