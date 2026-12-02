"""The resources and security planes must find a workload that is an Argo Rollout (#2352).

python-fawkes-path is a Rollout on AKS, so `kubectl get deployment python-fawkes-path`
finds nothing. Both planes try a Rollout first and fall back to a Deployment.
"""

import json
import re
import subprocess
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


@pytest.mark.parametrize("name", ["validate-golden-path-resources.sh", "validate-golden-path-security.sh"])
def test_workload_lookup_tries_a_rollout_first(name: str) -> None:
    lookups = [ln for ln in (SCRIPTS / name).read_text().splitlines() if 'get deployment "$deployment"' in ln]
    assert lookups, "expected a workload lookup"
    deployment_only = [ln.strip() for ln in lookups if "rollout.argoproj.io" not in ln]
    assert not deployment_only, f"Deployment-only lookup: {deployment_only}"


def test_priv_esc_check_reads_an_explicit_false() -> None:
    """jq's `//` replaces `false` as well as null, so `false // true` said a hardened pod was not hardened."""
    text = (SCRIPTS / "validate-golden-path-security.sh").read_text()
    match = re.search(r"priv_esc=\$\(echo \"\$dep_json\" \| jq -r '([^']+)'\)", text)
    assert match, "priv_esc jq expression not found"

    def run(security_context: dict) -> str:
        doc = {"spec": {"template": {"spec": {"containers": [{"securityContext": security_context}]}}}}
        out = subprocess.run(
            ["jq", "-r", match.group(1)], input=json.dumps(doc), capture_output=True, text=True, check=False
        )
        return out.stdout.strip()

    assert run({"allowPrivilegeEscalation": False}) == "false"  # hardened
    assert run({}) == "true"  # unset defaults to allowed
    assert run({"allowPrivilegeEscalation": True}) == "true"
