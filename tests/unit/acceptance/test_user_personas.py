"""Steps for user_personas.feature: the real personas under docs/research/personas/."""

import re
from pathlib import Path

from pytest_bdd import parsers, scenarios, then, when

from .research_docs import DOCS, broken_links, headings, links

scenarios("user_personas.feature")

PERSONAS = DOCS / "research/personas"
NAMES = ["platform-developer", "application-developer", "platform-consumer"]


@when(parsers.parse('I read the "{persona}" persona'), target_fixture="persona")
def persona(persona: str) -> Path:
    return PERSONAS / f"{persona}.md"


@then("it covers:")
def covers(persona: Path, datatable: list[list[str]]) -> None:
    missing = [row[0].strip() for row in datatable if row[0].strip() not in headings(persona, level=3)]
    assert not missing, f"missing: {missing}"


@when("I read the persona validation", target_fixture="validation")
def validation() -> Path:
    return PERSONAS / "VALIDATION.md"


@then("it has a section validating each of the three personas")
def validates_each(validation: Path) -> None:
    for name in NAMES:
        # each persona file names its persona as "## Persona: <Name> - ..."
        [title] = re.findall(r"^## Persona: (.+?) - ", (PERSONAS / f"{name}.md").read_text(), flags=re.MULTILINE)
        assert any(title in h and "Persona" in h for h in headings(validation)), f"no validation for {title}"


@then("it has a persona update schedule")
def schedule(validation: Path) -> None:
    assert "Persona Update Schedule" in headings(validation)


@when("I read the personas README", target_fixture="readme")
def readme() -> Path:
    return PERSONAS / "README.md"


@then("it links to each of the three personas and the persona template")
def lists(readme: Path) -> None:
    expected = {(PERSONAS / f"{n}.md").resolve() for n in NAMES} | {(DOCS / "research/templates/persona.md").resolve()}
    assert expected <= links(readme), f"not linked: {sorted(expected - links(readme))}"


@then("every relative link in the personas resolves")
def resolves() -> None:
    assert not broken_links(sorted(PERSONAS.glob("*.md")))
