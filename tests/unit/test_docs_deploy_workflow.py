"""The docs deploy commits from a repository it creates in site/, so the commit must carry its own identity."""

import os
import subprocess
from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "deploy.yml"


def test_deploy_step_publishes_one_commit_without_a_configured_identity(tmp_path: Path) -> None:
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["deploy"]["steps"]
    script = next(step["run"] for step in steps if "mkdocs build" in step.get("run", ""))

    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    mkdocs = bin_dir / "mkdocs"
    mkdocs.write_text("#!/bin/sh\nmkdir -p site && echo hello > site/index.html\n")
    mkdocs.chmod(0o755)

    # A runner has no global identity. useConfigOnly stops Git from guessing one from the host name.
    config = {
        "user.useConfigOnly": "true",
        f"url.{remote}.insteadOf": "https://x-access-token:token@github.com/owner/repo.git",
    }
    env = {
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "HOME": str(tmp_path),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_COUNT": str(len(config)),
        "GITHUB_SHA": "abc123",
        "GITHUB_TOKEN": "token",
        "GITHUB_REPOSITORY": "owner/repo",
    }
    for index, (key, value) in enumerate(config.items()):
        env[f"GIT_CONFIG_KEY_{index}"] = key
        env[f"GIT_CONFIG_VALUE_{index}"] = value

    result = subprocess.run(
        ["bash", "-e", "-c", script], check=False, cwd=tmp_path, env=env, capture_output=True, text=True
    )

    assert result.returncode == 0, result.stderr
    log = subprocess.run(
        ["git", "--git-dir", str(remote), "log", "--format=%an %s", "gh-pages"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert log.stdout.splitlines() == ["github-actions[bot] Deploy abc123"]
