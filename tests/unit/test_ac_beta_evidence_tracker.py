"""The AC-BETA evidence tracker lists every criterion in the spec, and no plan cites one that does not exist.

The spec says a criterion closes only with evidence linked on its issue; a merged PR is not evidence
(AGENTS.md section 9). The tracker is the one place that shows which criterion has which evidence.
This cannot tell whether a plan cites the right criterion, only that it cites a real one.
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FEATURE = REPO_ROOT / "docs/ai-sdlc/client-scale-delivery"
SPEC = FEATURE / "spec.md"
TRACKER = FEATURE / "evidence.md"
AC_ID = re.compile(r"AC-BETA-\d{2}")
STATUSES = {"Not passed", "Passed"}
EVIDENCE_LINK = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/\S+")


def spec_criteria() -> dict[str, str]:
    """Criterion id to its title, from the bold lead of each acceptance-criteria bullet."""
    found = re.findall(r"^- \*\*(AC-BETA-\d{2}) ([^*]+?)\.\*\*", SPEC.read_text(), flags=re.MULTILINE)
    return dict(found)


def tracker_rows() -> dict[str, list[str]]:
    """Criterion id to the cells of its table row."""
    rows: dict[str, list[str]] = {}
    for line in TRACKER.read_text().splitlines():
        if line.startswith("| AC-BETA-"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows[cells[0]] = cells
    return rows


def test_the_spec_defines_seven_criteria() -> None:
    assert list(spec_criteria()) == [f"AC-BETA-0{n}" for n in range(1, 8)]


def test_the_tracker_has_one_row_for_each_criterion_in_the_spec() -> None:
    assert list(tracker_rows()) == list(spec_criteria())


def test_each_tracker_row_carries_the_spec_title() -> None:
    for ac_id, title in spec_criteria().items():
        assert tracker_rows()[ac_id][1] == title, f"{ac_id} title differs from spec.md"


def test_each_status_is_known() -> None:
    for ac_id, cells in tracker_rows().items():
        assert cells[2] in STATUSES, f"{ac_id}: status {cells[2]!r} is not one of {sorted(STATUSES)}"


def test_a_passed_criterion_links_its_evidence() -> None:
    for ac_id, cells in tracker_rows().items():
        if cells[2] == "Passed":
            assert EVIDENCE_LINK.search(cells[3]), f"{ac_id} is Passed with no evidence link"


def test_every_criterion_a_plan_cites_exists_in_the_spec() -> None:
    known = set(spec_criteria())
    for path in (REPO_ROOT / "docs/ai-sdlc").rglob("*.md"):
        cited = set(AC_ID.findall(path.read_text()))
        assert cited <= known, f"{path.relative_to(REPO_ROOT)} cites {sorted(cited - known)}, not in spec.md"
