"""The deferred apps' busybox init containers use busybox 1.38.0 (#3601).

Trivy reads no OS packages in busybox's static image, so there's no CVE count to compare: 1.38.0 is the latest release.
"""

import re
from pathlib import Path

DEFERRED = Path(__file__).resolve().parents[2] / "platform" / "apps-deferred"


def test_every_deferred_busybox_is_1_38_0() -> None:
    tags = {
        f"{path.relative_to(DEFERRED)}: {tag}"
        for path in DEFERRED.rglob("*.yaml")
        for tag in re.findall(r"image:\s*\"?busybox:([\w.-]+)", path.read_text())
    }
    assert tags, "no busybox image in the deferred apps"
    assert all(t.endswith(": 1.38.0") for t in tags), sorted(tags)
