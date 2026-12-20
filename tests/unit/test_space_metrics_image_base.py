"""space-metrics rebuilds on the current Python base and takes OS fixes (#3054, AC-BETA-06).

The deployed image carried 62 high or critical findings that already had a fixed version, because the
Dockerfile pinned an older base and never ran `apt-get upgrade`. dora-metrics already does both.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _base(service: str) -> str:
    text = (ROOT / "services" / service / "Dockerfile").read_text()
    match = re.search(r"^FROM (python:\S+)", text, re.MULTILINE)
    assert match, f"services/{service}/Dockerfile has no python FROM"
    return match.group(1)


def test_space_metrics_uses_the_same_python_base_as_dora_metrics() -> None:
    assert _base("space-metrics") == _base("dora-metrics")


def test_space_metrics_applies_os_updates_when_it_builds() -> None:
    text = (ROOT / "services" / "space-metrics" / "Dockerfile").read_text()
    assert "apt-get update && apt-get upgrade -y" in text
    assert "rm -rf /var/lib/apt/lists/*" in text
