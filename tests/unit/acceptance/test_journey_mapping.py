"""Steps for journey_mapping.feature: the real journey maps under docs/research/journey-maps/."""

from pathlib import Path

from pytest_bdd import parsers, scenarios, then, when

from .research_docs import DOCS, broken_links, headings, links

scenarios("journey_mapping.feature")

MAPS = DOCS / "research/journey-maps"
JOURNEYS = sorted(MAPS.glob("0[1-9]-*.md"))
SECTIONS = {
    "1. Persona and Scenario",
    "2. Detailed Journey Stages",
    "5. Summary: Key Insights",
    "6. Validated Insights from User Research",
    "7. Improvement Roadmap",
}


@when(parsers.parse('I read the "{journey}" journey map'), target_fixture="journey")
def journey(journey: str) -> Path:
    return MAPS / f"{journey.strip()}.md"


@then("it has the persona, the stages, the key insights, the validated research and the improvement roadmap")
def complete(journey: Path) -> None:
    assert SECTIONS <= headings(journey), f"missing: {sorted(SECTIONS - headings(journey))}"


@when("I read the journey maps summary", target_fixture="summary")
def summary() -> Path:
    return MAPS / "00-SUMMARY.md"


@then("it links to all five journey maps")
def links_all(summary: Path) -> None:
    assert len(JOURNEYS) == 5
    assert {j.resolve() for j in JOURNEYS} <= links(summary)


@then("it has prioritised improvement opportunities and success metrics")
def prioritised(summary: Path) -> None:
    assert {"Prioritized Improvement Opportunities", "Success Metrics Summary"} <= headings(summary)


@when("I read the journey maps README", target_fixture="readme")
def readme() -> Path:
    return MAPS / "README.md"


@then("it links to the journey map template")
def template(readme: Path) -> None:
    assert (DOCS / "research/templates/journey-map.md").resolve() in links(readme)


@then("every relative link in the journey maps resolves")
def resolves() -> None:
    assert not broken_links(sorted(MAPS.glob("*.md")))
