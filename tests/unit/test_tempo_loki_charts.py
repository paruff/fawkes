"""Tempo and Loki come from the maintained community chart repo (#2383).

grafana.github.io deprecated the Tempo chart and keeps the Loki one for Grafana
Enterprise Logs only. Also guards the Tempo 3 config: the removed 2.x sections
and the retention that moved to the backend worker.
"""

from pathlib import Path

import pytest
import yaml

APPS = Path(__file__).resolve().parents[2] / "platform/apps"


def source(name: str) -> dict:
    """The chart source of one Application manifest."""
    return yaml.safe_load((APPS / name / f"{name}-application.yaml").read_text())["spec"]["source"]


@pytest.mark.parametrize("name", ["tempo", "loki"])
def test_chart_comes_from_the_community_repo(name: str) -> None:
    """Neither chart may go back to grafana.github.io."""
    assert source(name)["repoURL"] == "https://grafana-community.github.io/helm-charts"


def test_tempo_config_is_for_tempo_3_and_keeps_seven_days() -> None:
    config = yaml.safe_load(yaml.safe_load(source("tempo")["helm"]["values"])["config"])
    assert not {"ingester", "compactor"} & config.keys()
    # Retention is enforced by the worker; left unset it is Tempo's 14 days.
    assert config["backend_worker"]["compaction"]["block_retention"] == "168h"
    scheduler = config["backend_scheduler"]["provider"]["compaction"]["compaction"]
    assert scheduler["block_retention"] == "168h"
