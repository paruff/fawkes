"""Redis and busybox images from #3601 (the follow-up to #2385).

The owner asked for the latest stable images with the fewest critical and high CVEs. Trivy 0.77.0 on 23 Dec 2026:
redis:8.12.2-alpine had 9 high, redis:7-alpine 13 high, and the Debian redis:8.12.2 52 high. Trivy reads no OS
packages in busybox's static image, so busybox moves to its latest release, 1.38.0 (its own PR).
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REDIS = "redis:8.12.2-alpine"
REDIS_FILES = [
    ROOT / "scripts" / "smoke-service-image.sh",
    ROOT / "services" / "smart-alerting" / "docker-compose.yaml",
    ROOT / "platform" / "apps-deferred" / "hasura" / "redis.yaml",
]


def test_every_redis_image_is_the_pinned_alpine_release() -> None:
    for path in REDIS_FILES:
        found = set(re.findall(r"\bredis:[\w.-]+", path.read_text()))
        assert found == {REDIS}, f"{path.relative_to(ROOT)}: {found}"
