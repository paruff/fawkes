"""A push that drops a changed service's coverage below CI's floor is stopped locally (#2754)."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def hook() -> dict:
    config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
    hooks = [h for repo in config["repos"] for h in repo["hooks"]]
    (found,) = [h for h in hooks if h["id"] == "coverage-changed-services"]
    return found


def ci_floor() -> str:
    text = (ROOT / ".github/workflows/code-quality.yml").read_text()
    (floor,) = set(re.findall(r"FAIL_UNDER: \"?(\d+)", text))
    return floor


def test_the_hook_runs_on_push_with_the_ci_floor() -> None:
    assert hook()["stages"] == ["pre-push"]
    assert "scripts/coverage-services.sh" in hook()["entry"]
    assert f"FAIL_UNDER={ci_floor()}" in hook()["entry"]


def test_the_hook_tests_only_changed_services() -> None:
    assert "origin/main" in hook()["entry"]
    assert hook()["files"] == "^services/"


def test_parity_maps_the_hook() -> None:
    local_only = yaml.safe_load((ROOT / ".shift-left.yml").read_text())["local-only"]
    assert "coverage-changed-services" in {h["id"] for h in local_only}
