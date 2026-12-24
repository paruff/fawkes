"""Which Terraform roots CI plans for a change (#2353, found debugging PR #3042).

The reusable `terraform-plan.yml` (called by `terraform-apply.yml` on push/dispatch and
`terraform-pr-plan.yml` on pull_request) plans a root when a file under the root, or under
`infra/terraform/modules`, changes. An example or a README under `modules/` feeds no root, yet it
selected `infra/azure`, whose plan needs `backup_alert_email`, so adding the adopter example failed
CI. These tests run the step's own shell against a throwaway git repo.
"""

import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/terraform-plan.yml"
STEP = "Select changed root modules"
FILES = [
    "infra/azure/main.tf",
    "infra/azure-argocd/main.tf",
    "infra/terraform/argocd/main.tf",
    "infra/aws/main.tf",
    "infra/terraform/modules/azure/aks/main.tf",
    "infra/terraform/modules/azure/aks/README.md",
    "infra/terraform/modules/azure/examples/aks/main.tf",
    "infra/terraform/modules/azure/examples/adopter/aks/main.tf.example",
]
BACKEND = 'terraform {\n  backend "azurerm" {}\n}\n'
BACKENDS = ("infra/azure", "infra/azure-argocd", "infra/aws")


def _bash_has_mapfile() -> bool:
    """The step uses `mapfile` (bash 4+). macOS ships bash 3.2; the runner and Homebrew have 5."""
    env = {"PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"}
    done = subprocess.run(["bash", "-c", "type mapfile"], env=env, capture_output=True, check=False)
    return done.returncode == 0


def _step() -> dict:
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["terraform-plan"]["steps"]
    return next(s for s in steps if s.get("name") == STEP)


def _script() -> str:
    return _step()["run"]


def _no_backend_roots() -> list[str]:
    return _step()["env"].get("NO_BACKEND_ROOTS", "").split()


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=repo,
        # A git hook exports GIT_DIR/GIT_INDEX_FILE; inherited, they point this throwaway
        # repo's add/commit at the real repository and wipe its index.
        env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
        capture_output=True,
        text=True,
        check=True,
    )
    return done.stdout.strip()


def _run(
    tmp_path: Path, changed: str, event: str = "pull_request", backends: tuple[str, ...] = BACKENDS
) -> subprocess.CompletedProcess[str]:
    repo = tmp_path / "repo"
    for name in FILES:
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text("# before\n")
    for root in backends:
        (repo / root / "backend.tf").write_text(BACKEND)
    _git(tmp_path, "init", "-q", str(repo))
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base")
    base = _git(repo, "rev-parse", "HEAD")
    (repo / changed).write_text("# after\n")
    _git(repo, "commit", "-q", "-am", "change")
    out = tmp_path / "out"
    out.write_text("")
    env = {
        "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin",
        "EVENT_NAME": event,
        "ACTOR": "paruff",
        "PR_BASE_SHA": base,
        "PUSH_BEFORE_SHA": base,
        "HEAD_SHA": _git(repo, "rev-parse", "HEAD"),
        "HAS_AWS": "false",
        "HAS_AZURE": "true",
        "NO_BACKEND_ROOTS": " ".join(_no_backend_roots()),
        "GITHUB_OUTPUT": str(out),
        "GITHUB_STEP_SUMMARY": str(tmp_path / "summary"),
    }
    return subprocess.run(["bash", "-c", _script()], cwd=repo, env=env, capture_output=True, text=True, check=False)


def _select(tmp_path: Path, changed: str, event: str = "pull_request") -> dict[str, str]:
    done = _run(tmp_path, changed, event)
    assert done.returncode == 0, done.stdout + done.stderr
    return dict(line.split("=", 1) for line in (tmp_path / "out").read_text().splitlines() if "=" in line)


@pytest.mark.skipif(not _bash_has_mapfile(), reason="needs bash 4+ (mapfile)")
@pytest.mark.parametrize(
    ("changed", "roots", "aks_root"),
    [
        ("infra/azure/main.tf", "infra/azure", "false"),
        ("infra/terraform/modules/azure/aks/main.tf", "infra/azure,infra/terraform/argocd", "true"),
        ("infra/terraform/modules/azure/examples/adopter/aks/main.tf.example", "", "false"),
        ("infra/terraform/modules/azure/examples/aks/main.tf", "", "false"),
        ("infra/terraform/modules/azure/aks/README.md", "", "false"),
        # infra/azure-argocd installs Argo CD through ../terraform/argocd, so a change there must reach AKS too
        # (#3402's values change never planned the AKS root, so AKS kept the old values; #2721).
        ("infra/terraform/argocd/main.tf", "infra/terraform/argocd", "true"),
    ],
    ids=["a-root", "a-real-module", "adopter-example", "module-example", "module-readme", "argocd-module"],
)
def test_only_changes_that_feed_a_root_select_it(tmp_path: Path, changed: str, roots: str, aks_root: str) -> None:
    got = _select(tmp_path, changed)
    assert (got.get("roots", ""), got.get("aks_root")) == (roots, aks_root)


@pytest.mark.skipif(not _bash_has_mapfile(), reason="needs bash 4+ (mapfile)")
@pytest.mark.parametrize(
    ("changed", "roots"),
    [
        ("infra/azure/main.tf", ""),
        ("infra/terraform/modules/azure/aks/main.tf", "infra/terraform/argocd"),
    ],
    ids=["a-root", "a-real-module"],
)
def test_a_push_to_main_never_plans_infra_azure_for_apply(tmp_path: Path, changed: str, roots: str) -> None:
    """infra/azure is applied by hand: a CI apply would take the admin role and allowed IP for the runner (#3306)."""
    assert _select(tmp_path, changed, event="push").get("roots", "") == roots


@pytest.mark.skipif(not _bash_has_mapfile(), reason="needs bash 4+ (mapfile)")
def test_a_root_without_a_backend_is_named_in_a_warning(tmp_path: Path) -> None:
    """infra/terraform/argocd was never planned by CI, and nothing said so (#2977)."""
    done = _run(tmp_path, "infra/terraform/argocd/main.tf")
    assert done.returncode == 0, done.stdout + done.stderr
    warnings = [line for line in done.stdout.splitlines() if line.startswith("::warning")]
    assert len(warnings) == 1, done.stdout
    assert "infra/terraform/argocd" in warnings[0]
    assert "infra/terraform/argocd: not planned" in (tmp_path / "summary").read_text()


@pytest.mark.skipif(not _bash_has_mapfile(), reason="needs bash 4+ (mapfile)")
@pytest.mark.parametrize("root", ["infra/azure", "infra/azure-argocd"])
def test_a_changed_root_that_lost_its_backend_fails(tmp_path: Path, root: str) -> None:
    done = _run(tmp_path, f"{root}/main.tf", backends=tuple(b for b in BACKENDS if b != root))
    assert done.returncode == 1, done.stdout + done.stderr
    assert f"::error::{root} " in done.stdout


@pytest.mark.skipif(not _bash_has_mapfile(), reason="needs bash 4+ (mapfile)")
def test_a_changed_root_without_cloud_settings_is_named(tmp_path: Path) -> None:
    assert _run(tmp_path, "infra/aws/main.tf").returncode == 0
    assert "infra/aws: not planned" in (tmp_path / "summary").read_text()


def test_the_root_lists_match_the_repository() -> None:
    """Every root is allowlisted, and NO_BACKEND_ROOTS names exactly the ones with no backend."""
    loop = re.search(r"^\s*for r in (.+); do$", _script(), re.MULTILINE)
    assert loop
    allowlist = loop.group(1).split()
    declares = {
        str(f.parent.relative_to(ROOT))
        for f in (ROOT / "infra").rglob("*.tf")
        if not {".terraform", "modules"} & set(f.parts) and re.search(r'^\s*backend "', f.read_text(), re.MULTILINE)
    }
    assert [r for r in allowlist if not (ROOT / r).is_dir()] == []
    assert declares <= set(allowlist)
    assert set(_no_backend_roots()) == set(allowlist) - declares
