"""The catalog does not call placeholder design-system components production-ready (#2847).

Only Button renders a real element; the other 41 components are placeholder divs. Until they are
built, the Backstage entries stay experimental and the README says so.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DS = ROOT / "design-system"


def test_no_design_system_entity_claims_production():
    entities = [doc for doc in yaml.safe_load_all((DS / "catalog-info.yaml").read_text()) if doc]
    lifecycles = {e["metadata"]["name"]: e["spec"].get("lifecycle") for e in entities if "lifecycle" in e["spec"]}
    assert lifecycles, "no entity with a lifecycle found"
    assert all(v == "experimental" for v in lifecycles.values()), lifecycles


def test_readme_does_not_claim_production_ready_components():
    assert "production-ready" not in (DS / "README.md").read_text().lower()
