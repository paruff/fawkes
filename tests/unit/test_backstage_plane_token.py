"""The devex plane reads Backstage's catalog with a scoped static token (#2352).

Backstage returns 401 to an unauthenticated caller, so the plane needs a
credential that can read the catalog and nothing else.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BACKSTAGE = ROOT / "platform/apps/backstage"
PLANE = ROOT / "scripts/validate-golden-path-devex.sh"
SECRET = "backstage-plane-token"


def _backstage_values() -> dict:
    app = yaml.safe_load((BACKSTAGE / "backstage-application.yaml").read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])["backstage"]  # the chart reads only this key


def test_external_access_is_a_static_token_for_catalog_read_and_techdocs():
    entries = _backstage_values()["appConfig"]["backend"]["auth"]["externalAccess"]
    entry = next(e for e in entries if e["options"]["subject"] == "golden-path-plane")
    assert entry["type"] == "static"
    assert entry["options"]["token"] == "${BACKSTAGE_PLANE_TOKEN}"
    assert entry["options"]["subject"] == "golden-path-plane"
    # TechDocs has no permission list, so it is granted plugin-wide; that is the only plugin besides the catalog read.
    assert entry["accessRestrictions"] == [
        {"plugin": "catalog", "permission": ["catalog.entity.read"]},
        {"plugin": "techdocs"},
    ]


def test_the_token_comes_from_the_secret_and_not_from_git():
    env = {e["name"]: e for e in _backstage_values()["extraEnvVars"]}
    ref = env["BACKSTAGE_PLANE_TOKEN"]["valueFrom"]["secretKeyRef"]
    assert (ref["name"], ref["key"]) == (SECRET, "token")


def test_an_external_secret_materialises_it_from_openbao():
    docs = yaml.safe_load_all((ROOT / "platform/apps/openbao-secrets/externalsecrets.yaml").read_text())
    es = next(d for d in docs if d and d["metadata"]["name"] == SECRET)
    assert es["metadata"]["namespace"] == "fawkes"
    assert es["spec"]["dataFrom"] == [{"extract": {"key": f"fawkes/{SECRET}"}}]


def test_the_plane_sends_the_token_and_waits_for_the_port_forward():
    text = PLANE.read_text()
    assert "Authorization: Bearer" in text
    assert "BACKSTAGE_PLANE_TOKEN" in text
    assert "wait_for_http" in text


def test_the_image_default_config_is_still_loaded():
    # An explicit --config (the chart adds one for appConfig) replaces the image's own
    # app-config.yaml; without it the backend stops with "Missing required config value at 'backend.baseUrl'".
    assert _backstage_values()["args"] == ["--config", "/app/app-config.yaml"]


def test_the_reference_services_are_registered_in_the_catalog():
    # The devex plane looks up component python-fawkes-path; with no locations the catalog was empty (404).
    catalog = _backstage_values()["appConfig"]["catalog"]
    targets = {loc["target"] for loc in catalog["locations"] if loc["type"] == "url"}
    assert {
        "https://github.com/uFawkes/python-fawkes-path/blob/main/catalog-info.yaml",
        "https://github.com/uFawkes/java-fawkes-path/blob/main/catalog-info.yaml",
        "https://github.com/uFawkes/nodejs-fawkes-path/blob/main/catalog-info.yaml",
    } <= targets  # the templates location is registered too (#2354)
    assert "Component" in {kind for rule in catalog["rules"] for kind in rule["allow"]}
