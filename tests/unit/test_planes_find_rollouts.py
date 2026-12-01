"""The resources and security planes must find a workload that is an Argo Rollout (#2352).

python-fawkes-path is a Rollout on AKS, so `kubectl get deployment python-fawkes-path`
finds nothing. Both planes try a Rollout first and fall back to a Deployment.
"""

from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


@pytest.mark.parametrize("name", ["validate-golden-path-resources.sh", "validate-golden-path-security.sh"])
def test_workload_lookup_tries_a_rollout_first(name: str) -> None:
    lookups = [ln for ln in (SCRIPTS / name).read_text().splitlines() if 'get deployment "$deployment"' in ln]
    assert lookups, "expected a workload lookup"
    deployment_only = [ln.strip() for ln in lookups if "rollout.argoproj.io" not in ln]
    assert not deployment_only, f"Deployment-only lookup: {deployment_only}"
