"""Steps for usability_testing.feature: the real guide and templates under docs/."""

from pathlib import Path

from pytest_bdd import parsers, scenarios, then, when

from .research_docs import DOCS, broken_links, headings, links

scenarios("usability_testing.feature")

GUIDE = DOCS / "how-to/usability-testing-guide.md"
TEMPLATES = DOCS / "research/templates"
NAMES = [
    "usability-test-script",
    "usability-observation-checklist",
    "usability-analysis-template",
    "participant-screener",
]


@when("I read the usability testing guide", target_fixture="guide")
def guide() -> Path:
    return GUIDE


@then("it links to the test script, observation checklist, analysis template and participant screener")
def links_templates(guide: Path) -> None:
    expected = {(TEMPLATES / f"{n}.md").resolve() for n in NAMES}
    assert expected <= links(guide), f"not linked: {sorted(expected - links(guide))}"


@when(parsers.parse('I read the "{template}" template'), target_fixture="template")
def template(template: str) -> Path:
    return TEMPLATES / f"{template}.md"


@then(parsers.parse('it has the "{first}" and "{second}" sections'))
def sections(template: Path, first: str, second: str) -> None:
    assert {first, second} <= headings(template), sorted(headings(template))


@then("it asks for explicit consent to participate and to record")
def consent(guide: Path) -> None:
    text = guide.read_text()
    assert "Explicit verbal consent to participate" in text and "Explicit consent to record" in text


@then("it points to the consent form")
def consent_form(guide: Path) -> None:
    form = "docs/research/interviews/consent-form.md"
    assert form in guide.read_text() and (DOCS.parent / form).exists()


@then("every relative link in the usability guide and templates resolves")
def resolves() -> None:
    assert not broken_links([GUIDE] + [TEMPLATES / f"{n}.md" for n in NAMES])
