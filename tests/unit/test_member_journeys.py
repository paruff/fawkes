"""The member journey scenarios (tests/acceptance/member_journeys) stay tied to the release criteria.

Reads the .feature files only; no cluster.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
JOURNEYS = ROOT / "tests" / "acceptance" / "member_journeys"
FEATURES = sorted(JOURNEYS.glob("*.feature"))
SCENARIO = re.compile(r"^\s*Scenario( Outline)?:", re.MULTILINE)
CRITERION = re.compile(r"^@AC-(BETA|CP|1\.0)-\d\d$")
# Each release's criteria (docs/ai-sdlc/release-roadmap/plan.md and the GitHub milestones).
RELEASES = {
    "@v0.4": {"@AC-BETA-02", "@AC-BETA-04", "@AC-BETA-06"},
    "@v0.5": {"@AC-BETA-01", "@AC-BETA-05"},
    "@v0.6": {"@AC-BETA-03"},
    "@v0.7": {"@AC-CP-01", "@AC-CP-05"},
    "@v0.8": {"@AC-CP-02"},
    "@v1.0": {"@AC-CP-03", "@AC-CP-04", "@AC-1.0-01", "@AC-1.0-02"},
}


def _tags(feature: Path) -> set[str]:
    first = feature.read_text().splitlines()[0]
    return set(re.findall(r"@[\w.-]+", first))


def _runnable_scenarios(feature: Path) -> int:
    """A plain scenario counts once; an outline counts once per example row."""
    count, in_examples, header_seen = 0, False, False
    for line in feature.read_text().splitlines():
        stripped = line.strip()
        if re.match(r"Scenario Outline:", stripped):
            in_examples = False
        elif re.match(r"Scenario:", stripped):
            count += 1
            in_examples = False
        elif stripped.startswith("Examples:"):
            in_examples, header_seen = True, False
        elif in_examples and stripped.startswith("|"):
            if header_seen:
                count += 1
            header_seen = True
    return count


def test_there_are_member_journeys() -> None:
    assert FEATURES, "no member journey features"


def _criterion(feature: Path) -> str:
    criteria = [t for t in _tags(feature) if CRITERION.match(t)]
    assert len(criteria) == 1, f"{feature.name}: tags {sorted(_tags(feature))}"
    return criteria[0]


@pytest.mark.parametrize("feature", FEATURES, ids=lambda p: p.name)
def test_each_feature_names_exactly_one_criterion(feature: Path) -> None:
    assert _criterion(feature)[1:] in feature.read_text().splitlines()[1], "the Feature line repeats its criterion"


@pytest.mark.parametrize("feature", FEATURES, ids=lambda p: p.name)
def test_each_feature_names_the_release_its_criterion_ships_in(feature: Path) -> None:
    releases = [t for t in _tags(feature) if t in RELEASES]
    assert len(releases) == 1, f"{feature.name}: tags {sorted(_tags(feature))}"
    assert _criterion(feature) in RELEASES[releases[0]], (
        f"{feature.name}: {_criterion(feature)} is not a {releases[0]} criterion"
    )


def test_every_member_facing_criterion_through_1_0_has_a_journey() -> None:
    """AC-BETA-07 (docs match reality) is a document audit, not a member journey."""
    covered = {_criterion(f) for f in FEATURES}
    assert covered == set().union(*RELEASES.values())


@pytest.mark.parametrize("feature", FEATURES, ids=lambda p: p.name)
def test_unbound_features_are_marked_wip(feature: Path) -> None:
    steps = JOURNEYS / f"test_{feature.stem}.py"
    if not steps.exists():
        assert "@wip" in _tags(feature), f"{feature.name} has no step definitions, so it must be tagged @wip"


STEP = re.compile(r"^\s*(Given|When|Then|And|But) (.+)$", re.MULTILINE)
DECORATOR = re.compile(r"""@(?:given|when|then)\((?:parsers\.parse\()?(["'])(.+?)\1""")


def _step_patterns(steps_file: Path) -> list[re.Pattern[str]]:
    """Each step decorator's text as a regex; {name} fields match any text, as parsers.parse does."""
    patterns = []
    for _, text in DECORATOR.findall(steps_file.read_text()):
        parts = re.split(r"\{[^}]+\}", text)
        patterns.append(re.compile("^" + ".+".join(re.escape(p) for p in parts) + "$"))
    return patterns


@pytest.mark.parametrize("feature", FEATURES, ids=lambda p: p.name)
def test_every_step_of_a_bound_feature_has_a_definition(feature: Path) -> None:
    steps = JOURNEYS / f"test_{feature.stem}.py"
    if not steps.exists():
        pytest.skip("not bound yet")
    patterns = _step_patterns(steps) + _step_patterns(JOURNEYS / "conftest.py")
    missing = [t for _, t in STEP.findall(feature.read_text()) if not any(p.match(t.strip()) for p in patterns)]
    assert not missing, f"{feature.name}: no step definition for {missing}"


def test_scenario_count_is_recorded() -> None:
    """Changes here are deliberate: update the count with the scenarios (43 through 1.0 on 2026-12-20)."""
    assert sum(_runnable_scenarios(f) for f in FEATURES) == 43
    assert sum(len(SCENARIO.findall(f.read_text())) for f in FEATURES) == 27
