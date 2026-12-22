"""The resource-group module accepts the region the verification group lives in (#2353, run 51049209181).

`fawkes-verify-rg` is in spaincentral. The module's region allowlist did not include it, so building a cluster
from v0.3.170 failed on `Location must be a valid Azure region` before it created anything. Planning with another
region would instead replace the imported group, so the module has to accept the group's own region.
"""

import re
from pathlib import Path

VARIABLES = Path(__file__).resolve().parents[2] / "infra/terraform/modules/azure/resource-group/variables.tf"


def allowed_regions() -> set[str]:
    text = VARIABLES.read_text()
    block = text[text.index('variable "location"') :]
    listing = block[block.index("contains([") : block.index("], var.location)")]
    return set(re.findall(r'"([a-z0-9]+)"', listing))


def test_the_verification_groups_region_is_allowed() -> None:
    assert "spaincentral" in allowed_regions()


def test_the_list_still_has_the_regions_it_had() -> None:
    assert {"eastus2", "westeurope", "uksouth"} <= allowed_regions()
