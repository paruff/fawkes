"""A scoped static token lets the verifier run one template through the scaffolder API (#2354).

Sign-in is #2190; until then the scaffolder is reachable only with a service token. It is
limited to the scaffolder plugin, so unlike the plane token it cannot be used for anything else.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SECRET = "backstage-scaffolder-token"


def _backstage_values() -> dict:
    app = yaml.safe_load((ROOT / "platform/apps/backstage/backstage-application.yaml").read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])["backstage"]


def test_external_access_has_a_scaffolder_only_static_token():
    entries = _backstage_values()["appConfig"]["backend"]["auth"]["externalAccess"]
    entry = next(e for e in entries if e["options"]["subject"] == "golden-path-scaffolder")
    assert entry["type"] == "static"
    assert entry["options"]["token"] == "${BACKSTAGE_SCAFFOLDER_TOKEN}"
    # Creating a task makes the scaffolder resolve the template from the catalog with this token. Backstage
    # forwards a restricted token only to a plugin whose restriction has no permission list
    # (DefaultAuthService: "restricted and cannot be delegated"), so catalog is plugin-wide, not read-only.
    assert entry["accessRestrictions"] == [{"plugin": "scaffolder"}, {"plugin": "catalog"}]


def test_the_token_comes_from_the_secret_and_not_from_git():
    env = {e["name"]: e for e in _backstage_values()["extraEnvVars"]}
    ref = env["BACKSTAGE_SCAFFOLDER_TOKEN"]["valueFrom"]["secretKeyRef"]
    assert (ref["name"], ref["key"]) == (SECRET, "token")


def test_an_external_secret_materialises_it_from_openbao():
    docs = yaml.safe_load_all((ROOT / "platform/apps/openbao-secrets/externalsecrets.yaml").read_text())
    es = next(d for d in docs if d and d["metadata"]["name"] == SECRET)
    assert es["metadata"]["namespace"] == "fawkes"
    assert es["spec"]["dataFrom"] == [{"extract": {"key": f"fawkes/{SECRET}"}}]


def test_the_plane_token_reaches_only_the_catalog_and_techdocs():
    entries = _backstage_values()["appConfig"]["backend"]["auth"]["externalAccess"]
    plane = next(e for e in entries if e["options"]["subject"] == "golden-path-plane")
    assert plane["accessRestrictions"] == [
        {"plugin": "catalog", "permission": ["catalog.entity.read"]},
        {"plugin": "techdocs"},
    ]
