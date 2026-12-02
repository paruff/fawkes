"""The verification planes work on the runner, not only on a laptop (#2352)."""

import json
import os
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/golden-path-verification.yml"
SCRIPTS = ROOT / "scripts"


def _plane_step() -> dict:
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["verify"]["steps"]
    return next(s for s in steps if "validate-golden-path-" in s.get("run", ""))


def test_planes_that_call_gh_are_authenticated() -> None:
    # The runner has gh but no login; without GH_TOKEN devex, gitops and pipeline fail every run.
    assert _plane_step()["env"]["GH_TOKEN"] == "${{ github.token }}"


def test_tempo_check_waits_for_the_port_forward() -> None:
    text = (SCRIPTS / "validate-golden-path-observability.sh").read_text()
    tempo = text[text.index("pod/tempo-0") :]
    assert "wait_for_http" in tempo.split("check_", 1)[0]


def test_progressive_delivery_reads_the_rollout_despite_log_output(tmp_path: Path) -> None:
    # The Rollout JSON was captured together with the PASS log line, so jq failed on the colour codes.
    # Background analysis (canary.analysis) runs for the whole canary; it counts as analysis in the canary.
    canary = {"steps": [{"setWeight": 50}], "analysis": {"templates": [{"templateName": "t"}]}}
    rollout = {"spec": {"strategy": {"canary": canary}}, "status": {}}
    kubectl = tmp_path / "kubectl"
    kubectl.write_text(f"#!/usr/bin/env bash\n[[ \"$*\" == *'get rollout'* ]] && echo '{json.dumps(rollout)}'\n")
    kubectl.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"}
    done = subprocess.run(
        ["bash", str(SCRIPTS / "validate-golden-path-progressive-delivery.sh")],
        check=False,
        capture_output=True,
        text=True,
        env=env,
        cwd=tmp_path,
        timeout=60,
    )
    out = done.stdout + done.stderr
    assert "parse error" not in out and "jq:" not in out, out
    assert "Rollout uses canary strategy" in out, out
    assert "No analysis found in canary steps" not in out, out


def test_observability_generates_traffic_through_a_pod_not_a_deployment() -> None:
    # python-fawkes-path is a Rollout: `exec deploy/...` never finds it, so no trace was ever generated.
    text = (SCRIPTS / "validate-golden-path-observability.sh").read_text()
    assert 'exec -n "$NAMESPACE" deploy/' not in text
    assert "tempo-pf.log" in text.split("Tempo Reachable", 1)[1].split("return 1", 1)[0]
