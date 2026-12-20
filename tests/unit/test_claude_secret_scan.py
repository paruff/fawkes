"""The Claude Code secret gate finds its script from any directory and scans add-and-commit (#2509).

The hook runs before the command, so `git add x && git commit` has nothing staged yet; the gate scans
the work tree for such commands. It fails closed: a scan that finds a secret or can't run denies.
"""

import json
import random
import shutil
import string
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FILES = (
    "scripts/hooks/claude-secret-scan.sh",
    "scripts/hooks/pre-commit-secret-scan.sh",
    "scripts/check-secret-detection.sh",
)


def hook_command() -> str:
    settings = json.loads((ROOT / ".claude/settings.json").read_text())
    bash = [e for e in settings["hooks"]["PreToolUse"] if e["matcher"] == "Bash"]
    (cmd,) = [h["command"] for e in bash for h in e["hooks"] if "secret" in h["command"]]
    return cmd


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    for f in FILES:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / f, tmp_path / f)
    (tmp_path / "app").mkdir()
    (tmp_path / "app/clean.py").write_text("x = 1\n")
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(tmp_path)]
    subprocess.run([*git[:5], "init", "-q", str(tmp_path)], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run([*git, "commit", "-qm", "init"], check=True)
    return tmp_path


def plant_secret(repo: Path) -> None:
    token = "ghp_" + "".join(random.choices(string.ascii_letters + string.digits, k=36))
    (repo / "app/config.py").write_text(f'token = "{token}"\n')


def decision(repo: Path, command: str, cwd: Path | None = None) -> str:
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
    r = subprocess.run(
        ["bash", "-c", hook_command()],
        input=payload,
        capture_output=True,
        text=True,
        cwd=cwd or repo,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "CLAUDE_PROJECT_DIR": str(repo), "HOME": str(repo)},
        check=False,
    )
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout.strip() else "allow"


def test_a_secret_added_and_committed_in_one_command_is_denied(repo: Path) -> None:
    plant_secret(repo)
    assert decision(repo, "git add app/config.py && git commit -m 'add config'") == "deny"


def test_commit_all_is_scanned_too(repo: Path) -> None:
    plant_secret(repo)
    assert decision(repo, "git commit -am 'add config'") == "deny"


def test_a_clean_add_and_commit_is_allowed_from_a_subdirectory(repo: Path) -> None:
    (repo / "app/more.py").write_text("y = 2\n")
    assert decision(repo, "git add more.py && git commit -m more", cwd=repo / "app") == "allow"


def test_commands_that_only_mention_commit_are_not_scanned(repo: Path) -> None:
    plant_secret(repo)
    assert decision(repo, "pre-commit run --all-files") == "allow"


def test_a_missing_script_denies(repo: Path) -> None:
    (repo / "scripts/hooks/claude-secret-scan.sh").unlink()
    assert decision(repo, "git commit -m x") == "deny"
