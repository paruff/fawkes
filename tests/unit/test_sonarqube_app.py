"""SonarQube is set in one place and takes its image from the chart (#2390, ADR-040)."""

from pathlib import Path

import yaml

APPS = Path(__file__).resolve().parents[2] / "platform" / "apps"


def values() -> dict:
    app = yaml.safe_load((APPS / "sonarqube-application.yaml").read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])


def test_image_comes_from_the_chart() -> None:
    assert "image" not in values()
    assert values()["community"] == {"enabled": True}


def test_the_application_is_the_only_values_file() -> None:
    assert not list((APPS / "sonarqube").glob("*.yaml"))


def test_no_stale_chart_settings() -> None:
    found = values()
    # Chart 2026.5 has no postgresql subchart or podSecurityContext, and renamed jdbcOverwrite.enable.
    # Its security context defaults are already non-root; the old overrides changed only the group IDs.
    assert not {"postgresql", "podSecurityContext", "securityContext", "containerSecurityContext"} & set(found)
    assert found["jdbcOverwrite"]["enabled"] is True
    assert "enable" not in found["jdbcOverwrite"]
    # Git and JaCoCo support are built into SonarQube.
    assert not [url for url in found["plugins"]["install"] if "scm-git" in url or "jacoco" in url]


def test_search_heap_passes_the_elasticsearch_bootstrap_check() -> None:
    # Elasticsearch exits with code 78 when the initial and maximum heap differ.
    opts = values()["sonarProperties"]["sonar.search.javaAdditionalOpts"].split()
    heap = {opt[:4]: opt[4:] for opt in opts if opt.startswith("-Xm")}
    assert heap["-Xms"] == heap["-Xmx"]
