"""Journey-named make targets (docs/ai-sdlc/journey-names/plan.md) run the target they replace."""

import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
JOURNEYS = REPO_ROOT / "journeys.mk"
# Epic and acceptance-test IDs say how the repo was built, not what the person gets.
BUILD_IDS = re.compile(r"(^|-)(e\d|at|epic|issue|plane|beta)(-|$)")


def aliases() -> dict[str, str]:
    text = JOURNEYS.read_text()
    return dict(re.findall(r"^([a-z][a-z0-9-]+): ([a-z][a-z0-9-]+) ## ", text, re.MULTILINE))


def test_journey_targets_exist() -> None:
    assert len(aliases()) >= 30


def test_each_journey_target_runs_an_existing_target() -> None:
    makefile = (REPO_ROOT / "Makefile").read_text()
    missing = [old for old in aliases().values() if not re.search(rf"^{re.escape(old)}:", makefile, re.MULTILINE)]
    assert not missing, f"journey targets point at targets that don't exist: {missing}"


def test_journey_names_carry_no_build_ids() -> None:
    bad = [new for new in aliases() if BUILD_IDS.search(new)]
    assert not bad, f"journey names should say what the person gets, not an epic or test ID: {bad}"


def test_make_resolves_a_journey_target_to_the_old_one() -> None:
    dry = subprocess.run(
        ["make", "-n", "show-local-platform"], cwd=REPO_ROOT, capture_output=True, text=True, check=False
    )
    old = subprocess.run(["make", "-n", "dev-status"], cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    assert dry.returncode == 0, dry.stderr
    assert dry.stdout == old.stdout


def test_help_lists_journeys_first() -> None:
    out = subprocess.run(["make", "help"], cwd=REPO_ROOT, capture_output=True, text=True, check=True).stdout
    assert out.index("start-local-platform") < out.index("validate-at-e2-001")


def test_make_alone_still_shows_help() -> None:
    db = subprocess.run(["make", "-pn"], cwd=REPO_ROOT, capture_output=True, text=True, check=False).stdout
    assert ".DEFAULT_GOAL := help" in db
