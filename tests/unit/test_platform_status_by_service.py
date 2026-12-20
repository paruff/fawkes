"""generate-platform-status.sh reports each golden-path service separately (#2992)."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _run(tmp: Path, reports: dict[str, tuple[int, int]]) -> str:
    (tmp / "scripts").mkdir()
    (tmp / "docs").mkdir()
    (tmp / "reports").mkdir()
    shutil.copy(ROOT / "scripts" / "generate-platform-status.sh", tmp / "scripts")
    for name, (passed, total) in reports.items():
        body = {"timestamp": "t", "summary": {"total": total, "passed": passed, "failed": total - passed}}
        (tmp / "reports" / name).write_text(json.dumps(body))
    subprocess.run(["bash", str(tmp / "scripts" / "generate-platform-status.sh")], check=True, capture_output=True)
    return (tmp / "docs" / "PLATFORM_STATUS.md").read_text()


def test_one_row_per_service_for_a_service_plane(tmp_path: Path) -> None:
    out = _run(
        tmp_path,
        {
            "golden-path-pipeline-python-fawkes-path-validation-1.json": (5, 5),
            "golden-path-pipeline-nodejs-fawkes-path-validation-1.json": (3, 5),
        },
    )
    assert "| pipeline (python-fawkes-path) | 🟢 all passed | 5/5 |" in out
    assert "| pipeline (nodejs-fawkes-path) | 🟡 partial | 3/5 |" in out


def test_platform_plane_without_a_service_keeps_its_plain_row(tmp_path: Path) -> None:
    out = _run(tmp_path, {"golden-path-dora-validation-1.json": (2, 2)})
    assert "| dora | 🟢 all passed | 2/2 |" in out


def test_a_plane_with_no_report_is_still_no_data(tmp_path: Path) -> None:
    assert "| security | ⚪ no data |" in _run(tmp_path, {})
