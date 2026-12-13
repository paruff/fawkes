"""Steps for customer_advisory_board.feature: the real CAB documents under docs/."""

import re
from pathlib import Path

from pytest_bdd import parsers, scenarios, then, when

scenarios("customer_advisory_board.feature")

DOCS = Path(__file__).resolve().parents[3] / "docs"
CHARTER = DOCS / "CUSTOMER_ADVISORY_BOARD.md"
TEMPLATES = [
    DOCS / "research/templates/cab-nomination.md",
    DOCS / "research/templates/cab-meeting-agenda.md",
    DOCS / "research/templates/cab-feedback-form.md",
    DOCS / "research/data/cab-welcome-packet.md",
]
DOCUMENTS = [CHARTER, DOCS / "CUSTOMER_ADVISORY_BOARD_MEMBERS.md", DOCS / "how-to/run-advisory-board-meetings.md"]


def links(path: Path) -> set[Path]:
    """Relative Markdown links in a document, outside code and HTML comments, resolved against it."""
    text = re.sub(r"<!--.*?-->|```.*?```|`[^`\n]*`", "", path.read_text(), flags=re.DOTALL)
    targets = re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text)
    return {(path.parent / t).resolve() for t in targets if not re.match(r"[a-z]+:", t)}


@when("I read the CAB charter", target_fixture="charter")
def charter() -> str:
    return CHARTER.read_text()


@then("it has these sections:")
def sections(charter: str, datatable: list[list[str]]) -> None:
    headings = set(re.findall(r"^## (.+)$", charter, flags=re.MULTILINE))
    missing = [row[0] for row in datatable if row[0] not in headings]
    assert not missing, f"missing sections: {missing}"


@then(parsers.parse("it says the board has {size} members"))
def size(charter: str, size: str) -> None:
    assert f"**{size} members**" in charter


@then(parsers.parse("it says the board meets {cadence} for {duration}"))
def cadence(charter: str, cadence: str, duration: str) -> None:
    assert f"Attend {cadence} strategic meetings ({duration})" in charter
    assert f"**Duration**: {duration}" in charter


@then(parsers.parse('it names the private Mattermost channel "{channel}"'))
def channel(charter: str, channel: str) -> None:
    assert f"Mattermost `{channel}` (private)" in charter


@then("it links to the nomination template, meeting agenda, feedback form and welcome packet")
def template_links() -> None:
    missing = [str(t.relative_to(DOCS)) for t in TEMPLATES if t.resolve() not in links(CHARTER)]
    assert not missing, f"the charter does not link to: {missing}"


@then("every relative link in the charter, member directory, templates, welcome packet and how-to guide resolves")
def resolves() -> None:
    broken = [f"{d.relative_to(DOCS)} -> {t}" for d in DOCUMENTS + TEMPLATES for t in links(d) if not t.exists()]
    assert not broken, f"broken links: {broken}"
