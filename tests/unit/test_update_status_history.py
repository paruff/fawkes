"""scripts/update-status-history.py keeps 14 nights of suite reports for the status page (#3417, step 5)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "update-status-history.py"
REPORT = {"suite": "aks-smoke", "environment": "staging", "conclusion": "success"}


def _run(tmp: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    args = [
        sys.executable, str(SCRIPT),
        "--incoming", str(tmp / "incoming"),
        "--history", str(tmp / "history"),
        "--today", "2026-12-22",
        *extra,
    ]  # fmt: skip
    return subprocess.run(args, capture_output=True, text=True, check=False)


def _put(folder: Path, name: str, body: str | None = None) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(json.dumps(REPORT) if body is None else body)


def test_reports_are_filed_under_the_night_their_name_gives(tmp_path: Path) -> None:
    _put(tmp_path / "incoming", "suite-aks-smoke-staging-20261222T043112Z.json")
    _put(tmp_path / "incoming", "golden-path-dora-validation-20261221-235959.json")
    assert _run(tmp_path).returncode == 0
    assert (tmp_path / "history" / "2026-12-22" / "suite-aks-smoke-staging-20261222T043112Z.json").is_file()
    assert (tmp_path / "history" / "2026-12-21" / "golden-path-dora-validation-20261221-235959.json").is_file()


def test_other_files_and_unreadable_reports_are_left_out(tmp_path: Path) -> None:
    _put(tmp_path / "incoming", "notes.txt", "x")
    _put(tmp_path / "incoming", "suite-aks-smoke-staging-latest.json")
    _put(tmp_path / "incoming", "suite-aks-smoke-staging-20261222T043112Z.json", "{not json")
    run = _run(tmp_path)
    assert run.returncode == 0
    assert not list((tmp_path / "history").rglob("*.*"))
    assert "skipped" in run.stdout


def test_nights_older_than_fourteen_are_removed_and_other_folders_kept(tmp_path: Path) -> None:
    history = tmp_path / "history"
    for night in ("2026-12-08", "2026-12-09", "2026-12-22"):
        _put(history / night, f"suite-aks-smoke-staging-{night.replace('-', '')}T043112Z.json")
    _put(history / "notes", "readme.json")
    (tmp_path / "incoming").mkdir()
    assert _run(tmp_path).returncode == 0
    assert sorted(p.name for p in history.iterdir()) == ["2026-12-09", "2026-12-22", "notes"]


def test_stage_flattens_every_kept_report_for_the_generator(tmp_path: Path) -> None:
    _put(tmp_path / "history" / "2026-12-21", "suite-aks-smoke-staging-20261221T043112Z.json")
    _put(tmp_path / "incoming", "suite-lan-smoke-report-k3s-lan-20261222T053000Z.json")
    assert _run(tmp_path, "--stage", str(tmp_path / "reports")).returncode == 0
    assert sorted(p.name for p in (tmp_path / "reports").iterdir()) == [
        "suite-aks-smoke-staging-20261221T043112Z.json",
        "suite-lan-smoke-report-k3s-lan-20261222T053000Z.json",
    ]


def test_a_missing_incoming_folder_changes_nothing(tmp_path: Path) -> None:
    _put(tmp_path / "history" / "2026-12-21", "suite-aks-smoke-staging-20261221T043112Z.json")
    assert _run(tmp_path).returncode == 0
    assert [p.name for p in (tmp_path / "history").iterdir()] == ["2026-12-21"]
