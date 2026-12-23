"""Epic and acceptance-test targets leave the default `make help` (docs/ai-sdlc/journey-names/plan.md)."""

import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
EPIC_CHECK = re.compile(
    r"^(validate-e\d|validate-all|validate-at-e\d-\d+|validate-epic-[\w-]+|validate-discovery-metrics|validate-issue-112)$"
)


def make(*args: str) -> str:
    return subprocess.run(["make", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=True).stdout


def epic_targets() -> list[str]:
    names = re.findall(r"^([a-z][a-z0-9-]+):", (REPO_ROOT / "Makefile").read_text(), re.MULTILINE)
    return sorted({n for n in names if EPIC_CHECK.match(n)})


def listed(out: str) -> set[str]:
    return set(re.findall(r"^\s+(?:\x1b\[\d+m)?([a-z][a-z0-9-]+)", out, re.MULTILINE))


def test_there_are_epic_checks_to_hide() -> None:
    assert len(epic_targets()) >= 32


def test_default_help_hides_epic_checks() -> None:
    shown = sorted(listed(make("help")) & set(epic_targets()))
    assert not shown, f"make help still lists epic and acceptance-test targets: {shown}"


def test_help_says_where_the_epic_checks_are() -> None:
    assert "list-epic-checks" in make("help")


def test_list_epic_checks_shows_every_one() -> None:
    missing = sorted(set(epic_targets()) - listed(make("list-epic-checks")))
    assert not missing, f"make list-epic-checks leaves out: {missing}"


def test_list_epic_checks_groups_by_what_they_prove() -> None:
    out = make("list-epic-checks")
    assert "AI assistance:" in out
    assert out.index("AI assistance:") < out.index("validate-at-e2-009")


def test_hidden_targets_still_run() -> None:
    dry = subprocess.run(
        ["make", "-n", "validate-at-e3-006"], cwd=REPO_ROOT, capture_output=True, text=True, check=False
    )
    assert dry.returncode == 0, dry.stderr
