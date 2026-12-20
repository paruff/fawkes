"""The LAN release gate's smoke files (scripts/test-live-lan.sh, #2724).

Files join the gate once the nightly LAN smoke report (lan-smoke-report.yml) shows them with no
failures and no skips on k3s-lan. First report, 2026-12-20 (run 50653479901): Backstage, ingress,
logging and Postgres were clean.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GATE = ROOT / "scripts" / "test-live-lan.sh"

GATE_FILES = {
    "tests/smoke/test_smoke.py",
    "tests/smoke/test_argocd.py",
    "tests/smoke/test_backstage.py",
    "tests/smoke/test_ingress.py",
    "tests/smoke/test_logging.py",
    "tests/smoke/test_postgres.py",
}


def _gate_files() -> set[str]:
    return set(re.findall(r"tests/smoke/test_\w+\.py", GATE.read_text()))


def test_gate_runs_the_files_that_held_on_k3s_lan() -> None:
    assert _gate_files() == GATE_FILES


def test_every_gate_file_exists() -> None:
    missing = sorted(f for f in _gate_files() if not (ROOT / f).is_file())
    assert not missing, f"scripts/test-live-lan.sh names smoke files that do not exist: {missing}"
