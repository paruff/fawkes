"""Steps for dora_metrics.feature (AC-BETA-05) against a dev cluster.

The dashboard is read from the ConfigMap Grafana provisions it from, because Grafana's API needs a Grafana sign-in
(#3052). Counting one new deployment needs a deployment made by the run itself, which the nightly journeys (#3416)
make with the journey service, so that scenario skips until then and the feature keeps @wip.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

sys.path.insert(0, str(Path(__file__).parent))
import dora

scenarios("dora_metrics.feature")


@when(parsers.parse('I open the DORA metrics dashboard in Grafana for "{path}"'), target_fixture="dashboard")
def open_dashboard(path: str) -> dict:
    return {"path": path, "json": dora.provisioned_dashboard()}


@then("it shows deployment frequency, lead time, change failure rate and time to restore")
def shows_four_metrics(dashboard: dict) -> None:
    missing = dora.missing_metrics(dashboard["json"])
    assert not missing, f"the DORA dashboard has no per-service panel for {missing}"


@then("each comes from Fawkes recording rules, not sample data")
def from_recording_rules(dashboard: dict) -> None:
    sample = dora.sample_data_panels(dashboard["json"])
    assert not sample, f"these DORA panels draw sample data: {sample}"
    result = dora.dora_plane(dashboard["path"])
    assert result.returncode == 0, (
        f"the DORA plane failed for {dashboard['path']}:\n{(result.stdout + result.stderr)[-2000:]}"
    )


@given("my service was deployed to staging since the last measurement")
@then("its deployment frequency counts that deployment")
def new_deployment() -> None:
    pytest.skip("counting one deployment needs the nightly journey's own commit (#3416)")
