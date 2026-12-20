"""The pre-commit tool job runs `tflint --init` with a token, so it is not rate limited (#3054, #3141).

`terraform_tflint` runs `tflint --init`, which downloads the AWS plugin from GitHub's API. Without a token the call
is unauthenticated, shares the runner's IP limit and fails with `403 API rate limit exceeded`.
"""

import re
from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/pre-commit.yml"


def test_tool_hooks_step_has_a_github_token() -> None:
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["pre-commit-tool"]["steps"]
    (step,) = [s for s in steps if s.get("name") == "Run tool hooks"]
    assert step.get("env", {}).get("GITHUB_TOKEN") == "${{ github.token }}"


def pipe_into_grep_q(text: str) -> list[str]:
    """Lines that pipe into `grep -q`: under `pipefail` its early exit can SIGPIPE the producer (SC2337)."""
    return [line.strip() for line in text.splitlines() if re.search(r"\|\s*grep\s+-[a-zA-Z]*q", line)]


def test_no_pipeline_ends_in_grep_q() -> None:
    assert pipe_into_grep_q(WORKFLOW.read_text()) == []


def test_the_guard_finds_the_old_pattern() -> None:
    old = "if git diff --name-only \"$BASE\" HEAD | grep -Eq '^infra/'; then"
    assert pipe_into_grep_q(old) != []
