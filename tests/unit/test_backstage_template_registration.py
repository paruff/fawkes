"""The golden-path templates are in the catalog Backstage actually runs (#2354).

The chart renders the Application's appConfig, so the live catalog is this block, not
catalog-info.yaml. With no Template location the portal had nothing to scaffold from.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
LOCATION = "https://github.com/uFawkes/fawkes/blob/main/templates/location.yaml"


def _catalog() -> dict:
    app = yaml.safe_load((ROOT / "platform/apps/backstage/backstage-application.yaml").read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])["backstage"]["appConfig"]["catalog"]


def test_the_templates_location_is_registered():
    targets = {loc["target"] for loc in _catalog()["locations"] if loc["type"] == "url"}
    assert LOCATION in targets


def test_template_and_location_kinds_are_allowed():
    allowed = {kind for rule in _catalog()["rules"] for kind in rule["allow"]}
    assert {"Template", "Location"} <= allowed


def test_the_location_lists_every_beta_language():
    targets = yaml.safe_load((ROOT / "templates/location.yaml").read_text())["spec"]["targets"]
    assert "./python-service/template.yaml" in targets
    assert "./nodejs-service/template.yaml" in targets
