"""Terraform Checks runs when Terraform changes, and once a night for everything else (#3677)."""

import re
from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/terraform-checks.yml"
TERRAFORM_PATHS = {"**/*.tf", "infra/**", ".tflint.hcl", ".github/workflows/terraform-checks.yml"}


def triggers() -> dict:
    wf = yaml.safe_load(WORKFLOW.read_text())
    return wf.get("on") or wf[True]  # PyYAML reads the bare key `on` as True


def test_pushes_to_main_are_filtered_to_terraform_paths() -> None:
    push = triggers()["push"]
    assert push["branches"] == ["main"]
    assert set(push.get("paths", [])) == TERRAFORM_PATHS


def test_pull_requests_use_the_same_paths_as_pushes() -> None:
    assert triggers()["pull_request"].get("paths") == triggers()["push"].get("paths")


def test_it_runs_every_night() -> None:
    crons = [entry["cron"] for entry in triggers().get("schedule", [])]
    assert len(crons) == 1 and re.fullmatch(r"\d+ \d+ \* \* \*", crons[0]), crons
