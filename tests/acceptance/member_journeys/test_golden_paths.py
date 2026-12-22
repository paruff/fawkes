"""Steps for golden_paths.feature (AC-BETA-02) against a dev cluster and the reference repositories on GitHub.

Settings:
    GITHUB_TOKEN   optional; raises the GitHub API rate limit for the reference repository reads

The running checks need a kubeconfig for the cluster, as the GitOps plane does.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from pytest_bdd import parsers, scenarios, then, when

sys.path.insert(0, str(Path(__file__).parent))
import golden_paths
import journey_delivery

scenarios("golden_paths.feature")


@then(parsers.parse('the "{path}" application is Synced and Healthy in staging and production'))
def synced_and_healthy(path: str) -> None:
    failed = {}
    for env, namespace in golden_paths.ENVIRONMENTS.items():
        result = golden_paths.gitops_plane(path, namespace)
        if result.returncode != 0:
            failed[env] = (result.stdout + result.stderr)[-2000:]
    assert not failed, f"{path}: the GitOps plane failed in {sorted(failed)}:\n" + "\n".join(failed.values())


@then(parsers.parse('"{path}" answers on its health endpoint in staging and production'))
def answers_on_health(path: str) -> None:
    down = [
        env
        for env, namespace in golden_paths.ENVIRONMENTS.items()
        if not journey_delivery.health_in_staging(path, namespace)
    ]
    assert not down, f"{path} does not answer on /health in {down}"


@when(parsers.parse('I render the "{template}" template'), target_fixture="rendered")
def render(template: str) -> set[str]:
    return golden_paths.template_files(template)


# The step text holds both quote kinds, so the path is taken with its quotes and they are stripped here.
@then(parsers.parse("its files match the {quoted} reference repository's layout"))
def matches_reference(rendered: set[str], quoted: str) -> None:
    path = quoted.strip('"')
    reference = golden_paths.repo_files(f"uFawkes/{path}", token=os.environ.get("GITHUB_TOKEN"))
    missing = golden_paths.missing_from_reference(rendered, reference)
    assert not missing, f"the template creates files that paruff/{path} doesn't have: {missing}"
