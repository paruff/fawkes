"""The devex plane must look for catalog-info.yaml where python-fawkes-path lives now (#2352).

The service moved to its own repo, so the file is at that repo's root, not under
services/python-fawkes-path/ in this repo.
"""

from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "validate-golden-path-devex.sh"


def test_catalog_info_is_read_from_the_reference_repo() -> None:
    text = SCRIPT.read_text()
    assert "services/${SERVICE_NAME}/catalog-info.yaml" not in text, "stale in-repo path"
    assert 'gh api "repos/${REFERENCE_REPO}/contents/${CATALOG_INFO_PATH}"' in text
