"""generate-platform-status.sh shows every nightly suite per environment (#3417, step 2 of its plan)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITES = (
    "golden-path-verification",
    "aks-smoke",
    "release-gate-lan",
    "lan-smoke-report",
    "golden-path-acceptance",
    "member-journeys",
)


def _report(
    suite: str,
    env: str,
    finished: str,
    conclusion: str = "success",
    counts: tuple[int, int, int] = (10, 0, 0),
) -> dict:
    passed, failed, skipped = counts
    return {
        "suite": suite,
        "environment": env,
        "run_url": f"https://github.com/paruff/fawkes/actions/runs/{suite}-{finished}",
        "started_at": finished,
        "finished_at": finished,
        "conclusion": conclusion,
        "summary": {"total": passed + failed + skipped, "passed": passed, "failed": failed, "skipped": skipped},
    }


def _run(tmp: Path, reports: list[dict], raw: dict[str, str] | None = None, today: str = "2026-12-22") -> str:
    for d in ("scripts", "docs", "reports"):
        (tmp / d).mkdir()
    shutil.copy(ROOT / "scripts" / "generate-platform-status.sh", tmp / "scripts")
    for i, r in enumerate(reports):
        name = f"suite-{r['suite']}-{r['environment']}-{i}.json"
        (tmp / "reports" / name).write_text(json.dumps(r))
    for name, text in (raw or {}).items():
        (tmp / "reports" / name).write_text(text)
    env = {**os.environ, "STATUS_TODAY": today}
    script = str(tmp / "scripts" / "generate-platform-status.sh")
    subprocess.run(["bash", script], check=True, capture_output=True, env=env)
    return (tmp / "docs" / "PLATFORM_STATUS.md").read_text()


def _row(out: str, suite: str, env: str) -> str:
    rows = [line for line in out.splitlines() if line.startswith(f"| {suite} | {env} |")]
    assert len(rows) == 1, f"expected one row for {suite} in {env}, found {rows}"
    return rows[0]


def test_one_row_per_suite_and_environment(tmp_path: Path) -> None:
    out = _run(
        tmp_path,
        [
            _report("member-journeys", "k3s-lan", "2026-12-22T04:00:00Z", counts=(12, 0, 3)),
            _report("member-journeys", "staging", "2026-12-22T04:10:00Z", "failure", (10, 2, 3)),
        ],
    )
    assert "| 🟢 passed | 12 | 0 | 3 |" in _row(out, "member-journeys", "k3s-lan")
    assert "| 🔴 failed | 10 | 2 | 3 |" in _row(out, "member-journeys", "staging")


def test_the_newest_report_for_a_suite_and_environment_wins(tmp_path: Path) -> None:
    out = _run(
        tmp_path,
        [
            _report("aks-smoke", "staging", "2026-12-22T04:30:00Z", counts=(40, 0, 0)),
            _report("aks-smoke", "staging", "2026-12-21T04:30:00Z", "failure", (30, 10, 0)),
        ],
    )
    row = _row(out, "aks-smoke", "staging")
    assert "🟢 passed" in row
    assert "2026-12-22T04:30:00Z" in row
    assert "runs/aks-smoke-2026-12-22T04:30:00Z" in row


def test_every_known_suite_has_a_row_and_a_missing_one_is_no_data(tmp_path: Path) -> None:
    out = _run(tmp_path, [_report("release-gate-lan", "k3s-lan", "2026-12-22T05:00:00Z")])
    for suite in SUITES:
        if suite != "release-gate-lan":
            row = _row(out, suite, "—")
            assert "⚪ no data" in row
            assert "never" in row
            assert "🟢" not in row


def test_a_run_that_tested_nothing_is_red(tmp_path: Path) -> None:
    out = _run(tmp_path, [_report("lan-smoke-report", "k3s-lan", "2026-12-22T05:30:00Z", "error", (0, 0, 0))])
    assert "🔴 tested nothing" in _row(out, "lan-smoke-report", "k3s-lan")


def test_failed_checks_are_red_whatever_the_conclusion_says(tmp_path: Path) -> None:
    out = _run(tmp_path, [_report("golden-path-acceptance", "staging", "2026-12-22T06:00:00Z", "success", (8, 1, 0))])
    assert "🔴 failed" in _row(out, "golden-path-acceptance", "staging")


def test_an_unreadable_report_does_not_hide_the_others(tmp_path: Path) -> None:
    out = _run(
        tmp_path,
        [_report("release-gate-lan", "k3s-lan", "2026-12-22T05:00:00Z")],
        raw={"suite-aks-smoke-staging-x.json": "{not json"},
    )
    assert "🟢 passed" in _row(out, "release-gate-lan", "k3s-lan")
    assert "⚪ no data" in _row(out, "aks-smoke", "—")


def test_the_plane_table_is_still_there(tmp_path: Path) -> None:
    assert "| security | ⚪ no data |" in _run(tmp_path, [])


def _marks(row: str) -> str:
    """The last cell of a row: the marks for the last 7 nights, oldest first."""
    return row.rstrip(" |").rsplit("|", 1)[1].strip()


def test_seven_marks_oldest_first_with_a_gap_for_a_missing_night(tmp_path: Path) -> None:
    nights = ["2026-12-16", "2026-12-17", "2026-12-18", "2026-12-20", "2026-12-21", "2026-12-22"]
    reports = [_report("aks-smoke", "staging", f"{n}T04:30:00Z") for n in nights]
    reports[2] = _report("aks-smoke", "staging", "2026-12-18T04:30:00Z", "failure", (30, 10, 0))
    out = _run(tmp_path, reports)
    assert _marks(_row(out, "aks-smoke", "staging")) == "🟢🟢🔴⚪🟢🟢🟢"


def test_the_newest_run_of_a_night_gives_its_mark(tmp_path: Path) -> None:
    out = _run(
        tmp_path,
        [
            _report("release-gate-lan", "k3s-lan", "2026-12-22T05:00:00Z", "failure", (40, 2, 0)),
            _report("release-gate-lan", "k3s-lan", "2026-12-22T09:15:00Z"),
        ],
    )
    assert _marks(_row(out, "release-gate-lan", "k3s-lan")) == "⚪⚪⚪⚪⚪⚪🟢"


def test_nights_older_than_seven_are_ignored(tmp_path: Path) -> None:
    out = _run(tmp_path, [_report("lan-smoke-report", "k3s-lan", "2026-12-15T05:30:00Z", "failure", (1, 1, 0))])
    assert _marks(_row(out, "lan-smoke-report", "k3s-lan")) == "⚪⚪⚪⚪⚪⚪⚪"


def test_a_run_that_tested_nothing_marks_its_night_red(tmp_path: Path) -> None:
    out = _run(tmp_path, [_report("lan-smoke-report", "k3s-lan", "2026-12-22T05:30:00Z", "error", (0, 0, 0))])
    assert _marks(_row(out, "lan-smoke-report", "k3s-lan")).endswith("🔴")


def test_the_weekly_acceptance_suite_gets_one_mark_with_its_date(tmp_path: Path) -> None:
    out = _run(tmp_path, [_report("golden-path-acceptance", "staging", "2026-12-21T06:00:00Z")])
    assert _marks(_row(out, "golden-path-acceptance", "staging")) == "🟢 week of 2026-12-21"


def test_a_weekly_run_older_than_seven_nights_is_no_mark(tmp_path: Path) -> None:
    out = _run(tmp_path, [_report("golden-path-acceptance", "staging", "2026-12-14T06:00:00Z")], today="2026-12-22")
    assert _marks(_row(out, "golden-path-acceptance", "staging")) == "⚪ none this week"
