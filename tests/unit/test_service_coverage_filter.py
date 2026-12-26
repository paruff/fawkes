"""Python Service Coverage runs when something its tests read changes, and only then (#3677).

Merge gate counts a skipped job as passed, so a path missing from the filter hides a failure. These tests run the
filter script from code-quality.yml on a scratch repository.
"""

import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
JOBS = yaml.safe_load((ROOT / ".github/workflows/code-quality.yml").read_text())["jobs"]
DASHBOARD = "platform/apps/grafana/dashboards/discovery-metrics-dashboard.json"
ALERT = "- alert: HighWorkload\n  expr: devex_nasa_tlx_overall_workload > 70\n"


def git(repo: Path, *args: str) -> str:
    identity = ["-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]
    done = subprocess.run(["git", *identity, *args], cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def run_filter(repo: Path, base: str, head: str) -> subprocess.CompletedProcess[str]:
    """Run the filter step as a pull request from base to head would, with GitHub's default shell."""
    script = next(s["run"] for s in JOBS["detect-changes"]["steps"] if s.get("id") == "filter")
    values = {
        "github.event_name": "pull_request",
        "github.event.pull_request.base.sha": base,
        "github.event.pull_request.head.sha": head,
    }
    script = re.sub(r"\$\{\{ (.+?) \}\}", lambda m: values[m.group(1)], script)
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "GITHUB_OUTPUT": str(repo / "output")}
    return subprocess.run(["bash", "-e", "-c", script], cwd=repo, env=env, capture_output=True, text=True, check=False)


def outputs(repo: Path, path: str, content: str = "changed\n") -> dict[str, str]:
    """The filter's outputs for a pull request that writes one file."""
    git(repo, "init", "-q")
    git(repo, "commit", "-q", "--allow-empty", "-m", "base")
    base = git(repo, "rev-parse", "HEAD")
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(content)
    git(repo, "add", path)
    git(repo, "commit", "-q", "-m", "change")
    done = run_filter(repo, base, "HEAD")
    assert done.returncode == 0, done.stderr
    return dict(line.split("=", 1) for line in (repo / "output").read_text().splitlines())


def test_the_coverage_job_uses_its_own_filter() -> None:
    assert JOBS["python-service-coverage"]["if"] == "needs.detect-changes.outputs.service_coverage == 'true'"
    assert JOBS["detect-changes"]["outputs"].get("service_coverage") == "${{ steps.filter.outputs.service_coverage }}"


@pytest.mark.parametrize(
    "path",
    [
        "services/vsm/app/main.py",
        "services/common/requirements.txt",
        "scripts/coverage-services.sh",
        ".github/workflows/code-quality.yml",
        "pyproject.toml",
        DASHBOARD,
    ],
)
def test_runs_when_an_input_changes(tmp_path: Path, path: str) -> None:
    assert outputs(tmp_path, path).get("service_coverage") == "true"


def test_runs_when_the_alert_a_service_test_looks_for_changes(tmp_path: Path) -> None:
    changed = outputs(tmp_path, "platform/apps/prometheus/rules/devex.yaml", ALERT)
    assert changed.get("service_coverage") == "true"


@pytest.mark.parametrize("path", ["tests/unit/test_other.py", "scripts/other.py", "platform/apps/loki/values.yaml"])
def test_skips_an_unrelated_change(tmp_path: Path, path: str) -> None:
    assert outputs(tmp_path, path).get("service_coverage") == "false"


def test_other_python_jobs_still_run_on_an_unrelated_python_change(tmp_path: Path) -> None:
    assert outputs(tmp_path, "tests/unit/test_other.py")["python"] == "true"


def test_a_failed_diff_fails_the_step(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "base")
    assert run_filter(tmp_path, "0" * 40, "HEAD").returncode != 0


def test_every_platform_file_named_in_a_service_test_is_an_input(tmp_path: Path) -> None:
    named = {
        path
        for test in (ROOT / "services").glob("*/tests/**/*.py")
        for path in re.findall(r"[\"'](platform/[^\"']+\.\w+)[\"']", test.read_text())
    }
    assert DASHBOARD in named
    for number, path in enumerate(sorted(named)):
        repo = tmp_path / str(number)
        repo.mkdir()
        assert outputs(repo, path).get("service_coverage") == "true", path
