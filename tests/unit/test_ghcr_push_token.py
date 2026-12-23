"""Service images are pushed with a token that can write to the ghcr.io/paruff packages.

The repository moved to uFawkes/fawkes, so its GITHUB_TOKEN can no longer push to packages owned by the paruff
user (permission_denied, run 51119035762). The reusable golden-path workflow takes an optional secret and the
service callers pass it explicitly, one named secret and not `secrets: inherit`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
REUSABLE = WORKFLOWS / "reusable-python-service-golden-path.yml"
CALLER_USES = "./.github/workflows/reusable-python-service-golden-path.yml"
SECRET = "GHCR_PUSH_2PARUFF_TOKEN"


def _load(path: Path) -> dict[Any, Any]:
    data = yaml.safe_load(path.read_text())
    assert isinstance(data, dict), f"{path} is not a mapping"
    return data


def _callers() -> list[Path]:
    found = [
        p
        for p in sorted(WORKFLOWS.glob("*-ci.yml"))
        if any(job.get("uses") == CALLER_USES for job in _load(p).get("jobs", {}).values())
    ]
    # nps and ai-code-review were removed (legacy-service-removal); anomaly-detection follows and lowers this.
    assert len(found) == 4, f"expected four service callers, found {[p.name for p in found]}"
    return found


def test_the_reusable_workflow_declares_an_optional_push_token() -> None:
    triggers = _load(REUSABLE)[True]  # PyYAML reads the key `on` as True
    secret = triggers["workflow_call"]["secrets"]["ghcr-push-token"]
    assert secret.get("required") is False


def test_the_build_login_uses_the_push_token_as_the_paruff_user() -> None:
    steps = _load(REUSABLE)["jobs"]["build"]["steps"]
    login = next(s for s in steps if s.get("name") == "Login to GHCR")["with"]
    assert login["username"] == "paruff"
    assert "secrets.ghcr-push-token" in login["password"]


def test_the_signing_job_gets_the_push_token() -> None:
    sign = next(j for j in _load(REUSABLE)["jobs"].values() if j.get("uses", "").endswith("reusable-image-signing.yml"))
    assert "secrets.ghcr-push-token" in sign["secrets"]["registry-password"]
    assert sign["secrets"]["registry-username"] == "paruff"


def test_every_service_caller_passes_the_named_secret() -> None:
    wrong = []
    for path in _callers():
        job = next(j for j in _load(path)["jobs"].values() if j.get("uses") == CALLER_USES)
        if job.get("secrets") != {"ghcr-push-token": "${{ secrets." + SECRET + " }}"}:
            wrong.append(f"{path.name}: {job.get('secrets')!r}")
    assert not wrong, "\n".join(wrong)


@pytest.mark.parametrize("service", ["smart-alerting", "space-metrics", "dora-metrics"])
def test_service_runs_when_its_pipeline_changes(service: str) -> None:
    triggers = _load(WORKFLOWS / f"{service}-ci.yml")[True]
    wanted = {f".github/workflows/{service}-ci.yml", ".github/workflows/reusable-python-service-golden-path.yml"}
    for event in ("push", "pull_request"):
        assert wanted <= set(triggers[event]["paths"]), f"{service} {event}"
