"""The merged-PR query asks GitHub for release PRs only, inside the window (#3152).

paruff/fawkes merges about 18 PRs a day. Asking for every PR of the last 30 days hit the 500 result limit on
every refresh, so no gauge was ever published, and fetched the commits of every PR to find the few releases.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from unittest.mock import patch

from app import main
from app.collectors.github import GitHubCollector

SINCE = datetime(2026, 1, 1, tzinfo=UTC)
UNTIL = datetime(2026, 2, 1, tzinfo=UTC)
PREFIX = "chore(main): release"


def _pr(number: int, title: str) -> dict:
    return {"number": number, "title": title, "mergedAt": "2026-01-15T12:00:00+00:00"}


def _fake_gh(listing: list[dict]):
    calls: list[list[str]] = []

    def run(argv, **_kwargs):
        calls.append(argv)
        stdout = json.dumps(listing) if argv[1:3] == ["pr", "list"] else json.dumps({"commits": []})
        return type("Result", (), {"stdout": stdout})()

    return run, calls


def _search_of(call: list[str]) -> str:
    return call[call.index("--search") + 1]


def test_the_search_carries_both_date_bounds_and_the_title_filter() -> None:
    run, calls = _fake_gh([])
    with patch("app.collectors.github.subprocess.run", side_effect=run):
        GitHubCollector().list_merged_prs("o/r", SINCE, UNTIL, title_prefix=PREFIX)
    search = _search_of(calls[0])
    assert "merged:2026-01-01..2026-02-01" in search
    assert f'"{PREFIX}"' in search
    assert "in:title" in search


def test_without_a_title_prefix_the_search_is_only_the_date_range() -> None:
    run, calls = _fake_gh([])
    with patch("app.collectors.github.subprocess.run", side_effect=run):
        GitHubCollector().list_merged_prs("o/r", SINCE, UNTIL)
    assert _search_of(calls[0]) == "merged:2026-01-01..2026-02-01"


def test_only_matching_prs_have_their_commits_fetched() -> None:
    # GitHub title search matches words, not a prefix, so the collector still checks the prefix itself.
    run, calls = _fake_gh(
        [
            _pr(1, "chore(main): release 1.2.0"),
            _pr(2, "docs: how to chore(main): release by hand"),
            _pr(3, "chore(main): release 1.3.0"),
        ]
    )
    with patch("app.collectors.github.subprocess.run", side_effect=run):
        prs = GitHubCollector().list_merged_prs("o/r", SINCE, UNTIL, title_prefix=PREFIX)
    viewed = [c[c.index("view") + 1] for c in calls if "view" in c]
    assert viewed == ["1", "3"]
    assert [pr.id for pr in prs] == ["1", "3"]


def test_the_metrics_refresh_asks_for_release_prs_only() -> None:
    with patch("app.main.get_collector") as get_collector:
        get_collector.return_value.list_merged_prs.return_value = []
        main._compute_metrics()
    assert get_collector.return_value.list_merged_prs.call_args.kwargs["title_prefix"] == main.RELEASE_TITLE_PREFIX
