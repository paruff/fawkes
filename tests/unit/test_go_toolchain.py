"""CI builds Go with the latest stable release (#3601).

The owner asked for the latest stable versions (#2385). Go 1.27.5 was the newest release on 23 Dec 2026 (the golang
image tags on Docker Hub), and `go vet ./...` in tests/terratest passes with it. The go.mod files keep `go 1.26` as
the minimum language version, which CI's toolchain must not fall below.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CI_GO = "1.27"


def workflow_go_versions() -> set[str]:
    return {
        v
        for path in (ROOT / ".github" / "workflows").glob("*.yml")
        for v in re.findall(r'^\s*go-version:\s*"([\d.]+)"', path.read_text(), re.MULTILINE)
    }


def test_ci_uses_the_latest_stable_go() -> None:
    assert workflow_go_versions() == {CI_GO}


def test_no_module_needs_a_newer_go_than_ci() -> None:
    for mod in (ROOT / "go.mod", ROOT / "tests" / "terratest" / "go.mod"):
        (minimum,) = re.findall(r"^go (\d+\.\d+)", mod.read_text(), re.MULTILINE)
        assert tuple(map(int, minimum.split("."))) <= tuple(map(int, CI_GO.split("."))), mod
