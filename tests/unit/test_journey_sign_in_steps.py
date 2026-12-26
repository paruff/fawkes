"""The sign_in journey runs the step each scenario names (tests/acceptance/member_journeys/test_sign_in.py).

On AKS the DORA dashboard scenario was skipped, not run: "I open {front_door}" also matched its step (#3416). This runs
that scenario with the calls to Argo CD, Dex and Grafana replaced, so it passes only if its own steps ran.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

JOURNEYS = Path(__file__).resolve().parents[1] / "acceptance" / "member_journeys"
FAKES = """
import sys
sys.path.insert(0, {journeys!r})
import argocd_dex, grafana_dex
argocd_dex.sign_in = lambda *a, **k: object()
grafana_dex.sign_in = lambda *a, **k: object()
grafana_dex.dashboard = lambda session, url, uid: {{"dashboard": {{"uid": uid}}, "meta": {{"canSave": {can_save}}}}}
"""


def _run_dashboard_scenario(tmp_path: Path, can_save: bool) -> str:
    (tmp_path / "fake_dex.py").write_text(FAKES.format(journeys=str(JOURNEYS), can_save=can_save))
    env = {
        **os.environ,
        "PYTHONPATH": str(tmp_path),
        "FAWKES_ARGOCD_URL": "http://argocd.test",
        "FAWKES_GRAFANA_URL": "http://grafana.test",
        "FAWKES_DEX_DEVELOPER_PASSWORD": "unused",
    }
    args = ["-o", "addopts=", "-p", "no:cacheprovider", "-p", "fake_dex", "-rs", "-k", "dashboards"]
    result = subprocess.run(
        [sys.executable, "-m", "pytest", *args, str(JOURNEYS / "test_sign_in.py")],
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    return result.stdout + result.stderr


@pytest.mark.parametrize(("can_save", "outcome"), [(False, "1 passed"), (True, "1 failed")])
def test_the_dashboard_scenario_checks_whether_grafana_lets_a_developer_save(
    tmp_path: Path, can_save: bool, outcome: str
) -> None:
    output = _run_dashboard_scenario(tmp_path, can_save)
    assert outcome in output, output
