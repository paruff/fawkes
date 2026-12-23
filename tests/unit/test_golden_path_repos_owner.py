"""The golden-path repositories moved from paruff to the uFawkes org on 2026-12-22.

GitHub redirects git and API reads from the old names, so running apps kept syncing, but a webhook now reports
uFawkes/<repo>: Tekton triggers that match paruff/<repo> never start a build. Every file that names one of these
repositories names it under uFawkes. Container images stay at ghcr.io/paruff (packages don't move with a repo).
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = [
    *sorted((ROOT / "platform" / "apps" / "tekton").glob("*.yaml")),
    *sorted((ROOT / "platform" / "apps" / "golden-paths").glob("*/config.yaml")),
    *sorted((ROOT / "platform" / "apps" / "python-fawkes-path").glob("*.yaml")),
    ROOT / "platform" / "apps" / "backstage" / "backstage-application.yaml",
    ROOT / "templates" / "location.yaml",
    *sorted((ROOT / "templates").glob("*/template.yaml")),
    *sorted((ROOT / "templates").glob("*/gitops-skeleton/**/*.yaml")),
    ROOT / "scripts" / "lib" / "golden-path-service.sh",
    ROOT / ".github" / "workflows" / "reusable-image-signing.yml",
    *sorted((ROOT / "scripts").glob("validate-golden-path-*.sh")),
    *sorted((ROOT / "tests" / "acceptance" / "member_journeys").glob("*.py")),
]
# paruff/<repo> or a paruff-only pattern, unless it is an image path (ghcr.io/paruff/...). The `-` lookbehind skips
# names like sbom-paruff/..., but not a shell default such as ${REPO:-paruff/fawkes}.
OLD = re.compile(
    r"(?<!ghcr\.io/)(?:(?<![\w.-])|(?<=:-))paruff/(?:[\w.-]*fawkes-path(?:-gitops)?\b|fawkes\b|\[a-z0-9\])"
)


def test_every_golden_path_repository_is_named_under_ufawkes() -> None:
    stale = {
        f"{path.relative_to(ROOT)}:{n}: {line.strip()}"
        for path in FILES
        for n, line in enumerate(path.read_text().splitlines(), 1)
        if OLD.search(line)
    }
    assert not stale, "\n".join(sorted(stale))


def test_the_tekton_triggers_match_the_ufawkes_names() -> None:
    listener = (ROOT / "platform" / "apps" / "tekton" / "eventlistener-github-skeleton.yaml").read_text()
    assert "body.repository.full_name == 'uFawkes/python-fawkes-path'" in listener
    assert "'^uFawkes/[a-z0-9]+(-[a-z0-9]+)*-fawkes-path$'" in listener
