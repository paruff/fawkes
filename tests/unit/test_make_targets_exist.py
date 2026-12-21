"""Every script a make target runs exists, so no target fails with "No such file"."""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = re.compile(r"""(?:^|[\s@"'(])\.?/?(scripts/[\w./-]+\.(?:sh|py))""", re.MULTILINE)


def test_make_targets_point_at_existing_scripts() -> None:
    scripts = sorted(set(SCRIPT.findall((REPO_ROOT / "Makefile").read_text())))
    assert scripts, "found no scripts in the Makefile"
    missing = [s for s in scripts if not (REPO_ROOT / s).is_file()]
    assert not missing, f"make targets run scripts that don't exist: {missing}"
