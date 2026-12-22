"""gitops-promote never reaches production without an approved PR (#3053).

The staging bump merges as a normal PR (no ``--admin``, which would bypass code-owner review).
A second step only opens a PR that pins ``overlays/prod``; it never merges it.
The step scripts are run for real against local git repos, with ``gh`` stubbed.
"""

import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "platform" / "apps" / "tekton" / "golden-path-pipeline.yaml"
IMAGE = "ghcr.io/paruff/demo"
GITOPS = "paruff/demo-gitops"


def _steps() -> dict[str, str]:
    for doc in yaml.safe_load_all(PIPELINE.read_text()):
        for task in (doc or {}).get("spec", {}).get("tasks", []):
            if task["name"] == "gitops-promote":
                return {s["name"]: s["script"] for s in task["taskSpec"]["steps"]}
    raise AssertionError("gitops-promote task not found")


def _git(cwd: Path, *args: str) -> str:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@t",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@t",
    }
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout.strip()


class Fixture:
    def __init__(self, tmp: Path, *, prod_overlay: str | None) -> None:
        self.tmp = tmp
        app = tmp / "app.git"
        work = tmp / "app-work"
        _git(tmp, "init", "-q", "--bare", "-b", "main", str(app))
        _git(tmp, "clone", "-q", str(app), str(work))
        (work / "f").write_text("x")
        _git(work, "add", "f")
        _git(work, "commit", "-qm", "init")
        _git(work, "push", "-q", "origin", "HEAD:main")
        self.tag = _git(work, "rev-parse", "--short=7", "HEAD")
        self.app = app

        gitops = tmp / "gitops.git"
        gwork = tmp / "gitops-work"
        _git(tmp, "init", "-q", "--bare", "-b", "main", str(gitops))
        _git(tmp, "clone", "-q", str(gitops), str(gwork))
        (gwork / "base").mkdir()
        (gwork / "base" / "deployment.yaml").write_text(f"      image: {IMAGE}:0000000\n")
        if prod_overlay is not None:
            (gwork / "overlays" / "prod").mkdir(parents=True)
            (gwork / "overlays" / "prod" / "kustomization.yaml").write_text(prod_overlay)
        _git(gwork, "add", "-A")
        _git(gwork, "commit", "-qm", "init")
        _git(gwork, "push", "-q", "origin", "HEAD:main")
        self.gitops = gitops

        bin_dir = tmp / "bin"
        bin_dir.mkdir()
        self.gh_log = tmp / "gh.log"
        # gh stub: record the call; `pr merge` lands the branch on main like GitHub would.
        stub = (
            "#!/bin/sh\n"
            f'echo "$@" >> "{self.gh_log}"\n'
            'if [ "$1 $2" = "pr merge" ]; then\n'
            f'  git -C "{tmp}/gitops-work" fetch -q origin "$3" && git -C "{tmp}/gitops-work" push -q origin FETCH_HEAD:main\n'
            "fi\n"
            'if [ "$1 $2" = "pr list" ]; then exit 0; fi\n'
            'if [ "$1" = "api" ]; then echo 1; fi\n'
        )
        (bin_dir / "gh").write_text(stub)
        (bin_dir / "apk").write_text("#!/bin/sh\nexit 0\n")
        if subprocess.run(["sed", "--version"], check=False, capture_output=True).returncode != 0:
            # BSD sed (macOS) wants `-i ''`; the Tekton image has GNU/busybox sed.
            (bin_dir / "sed").write_text(
                '#!/bin/sh\nif [ "$1" = "-i" ]; then shift; exec /usr/bin/sed -i "" "$@"; fi\nexec /usr/bin/sed "$@"\n'
            )
            (bin_dir / "sed").chmod(0o755)
        for name in ("gh", "apk"):
            (bin_dir / name).chmod(0o755)
        self.bin = bin_dir

    def run(self, step: str) -> subprocess.CompletedProcess[str]:
        script = _steps()[step]
        values = {
            "params.repo-url": f"file://{self.app}",
            "params.gitops-repo": GITOPS,
            "params.app-repo": "paruff/demo",
            "params.image-name": IMAGE,
            "params.new-tag": self.tag,
        }
        for key, value in values.items():
            script = script.replace(f"$({key})", value)
        script = script.replace("WORK=/tmp/gitops", f"WORK={self.tmp}/clone-{step}")
        env = {
            **os.environ,
            "PATH": f"{self.bin}:{os.environ['PATH']}",
            "GH_TOKEN": "tok",
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": f"url.file://{self.gitops}.insteadOf",
            "GIT_CONFIG_VALUE_0": f"https://x-access-token:tok@github.com/{GITOPS}.git",
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@t",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@t",
        }
        return subprocess.run(["sh", "-c", script], env=env, check=False, capture_output=True, text=True, cwd=self.tmp)

    def main_file(self, path: str) -> str:
        return _git(self.tmp, "--git-dir", str(self.gitops), "show", f"main:{path}")

    def gh_calls(self) -> list[str]:
        return self.gh_log.read_text().splitlines() if self.gh_log.exists() else []


PINNED = f"resources:\n  - ../../base\nimages:\n  - name: {IMAGE}\n    newTag: '0000000'\n"
UNPINNED = "resources:\n  - ../../base\nnamespace: prod\n"


def test_no_promote_script_uses_admin_merge() -> None:
    for name, script in _steps().items():
        assert "--admin" not in script, f"{name}: an admin merge bypasses code-owner review"


def test_production_step_exists_and_never_merges() -> None:
    steps = _steps()
    assert "open-production-pr" in steps
    assert "gh pr create" in steps["open-production-pr"]
    assert not re.search(r"gh pr merge|--auto", steps["open-production-pr"])


@pytest.mark.parametrize("prod_overlay", [PINNED, UNPINNED])
def test_staging_bump_merges_and_prod_gets_an_unmerged_pr(tmp_path: Path, prod_overlay: str) -> None:
    fx = Fixture(tmp_path, prod_overlay=prod_overlay)

    staging = fx.run("open-promotion-pr")
    assert staging.returncode == 0, staging.stderr
    assert f"{IMAGE}:{fx.tag}" in fx.main_file("base/deployment.yaml")
    assert any(c.startswith("pr merge") and "--admin" not in c for c in fx.gh_calls())

    prod = fx.run("open-production-pr")
    assert prod.returncode == 0, prod.stderr
    # main's prod overlay is untouched: only an approved PR may change it.
    assert fx.main_file("overlays/prod/kustomization.yaml") == prod_overlay.strip()
    creates = [c for c in fx.gh_calls() if c.startswith("pr create") and "promote-prod/" in c]
    assert len(creates) == 1, fx.gh_calls()
    assert not [c for c in fx.gh_calls() if c.startswith("pr merge") and "promote-prod" in c]
    branch = f"promote-prod/{fx.tag}"
    edited = _git(tmp_path, "--git-dir", str(fx.gitops), "show", f"{branch}:overlays/prod/kustomization.yaml")
    assert f"newTag: {fx.tag}" in edited.replace("'", "").replace('"', "")
    assert edited.count(IMAGE) == 1


def test_a_repo_without_a_prod_overlay_is_skipped_not_failed(tmp_path: Path) -> None:
    fx = Fixture(tmp_path, prod_overlay=None)
    assert fx.run("open-promotion-pr").returncode == 0
    result = fx.run("open-production-pr")
    assert result.returncode == 0, result.stderr
    assert not [c for c in fx.gh_calls() if "promote-prod/" in c]


def test_a_replayed_run_does_not_propose_an_older_tag(tmp_path: Path) -> None:
    fx = Fixture(tmp_path, prod_overlay=PINNED)
    fx.tag = "abcdef1"  # not the tip of the app repo's main
    assert fx.run("open-production-pr").returncode == 0
    assert not [c for c in fx.gh_calls() if "promote-prod/" in c]
