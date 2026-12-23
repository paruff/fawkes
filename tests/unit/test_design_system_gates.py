"""The design system's type check, lint, build and tests run in the hooks and in CI on any design-system change.

TypeScript 7 (#3335) came in through a package.json-only PR on 2026-12-20 and broke the lint, the build and the type
check, unnoticed: CI ran the TypeScript job only when .ts/.js files changed, and no hook or job ran the build.
"""

import json
import re
from functools import cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DS = ROOT / "design-system"
CODE_QUALITY = ROOT / ".github/workflows/code-quality.yml"


@cache
def hooks() -> dict[str, dict]:
    config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
    return {h["id"]: h for repo in config["repos"] for h in repo["hooks"]}


def typescript_job_steps() -> str:
    job = yaml.safe_load(CODE_QUALITY.read_text())["jobs"]["typescript-quality"]
    return "\n".join(step.get("run", "") for step in job["steps"])


def test_ci_runs_the_typescript_job_on_any_design_system_change() -> None:
    detect = CODE_QUALITY.read_text()
    # The old filter only matched source files, so a dependency bump in package.json skipped the job.
    assert "grep -qE '\\.(ts|tsx|js|jsx)$'" not in detect
    assert re.search(r"git diff --name-only \"\$BASE\" \"\$HEAD\" -- design-system/", detect)


def test_ci_typescript_job_lints_type_checks_builds_and_tests() -> None:
    steps = typescript_job_steps()
    for command in ("npm run lint", "npx tsc --noEmit", "npm run build", "npm test"):
        assert command in steps, command


def test_hooks_cover_design_system_package_changes() -> None:
    for hook_id in ("tsc", "design-system-lint", "design-system-build-test"):
        hook = hooks()[hook_id]
        assert re.search(hook["files"], "design-system/package.json"), hook_id
        assert re.search(hook["files"], "design-system/src/components/Button/Button.tsx"), hook_id


def test_slow_design_system_checks_run_on_push() -> None:
    # Hooks over 5s run on pre-push (#2730); build plus tests take about 11s.
    assert hooks()["design-system-build-test"]["stages"] == ["pre-push"]
    assert hooks()["design-system-lint"].get("stages", ["pre-commit"]) == ["pre-commit"]


def test_typescript_stays_below_7_until_its_tooling_supports_it() -> None:
    # TypeScript 7 ships no JS compiler API, which typescript-eslint and @rollup/plugin-typescript load.
    version = json.loads((DS / "package.json").read_text())["devDependencies"]["typescript"]
    major = re.search(r"\d+", version)
    assert major, version
    assert int(major.group()) < 7
    ignores = next(
        u
        for u in yaml.safe_load((ROOT / ".github/dependabot.yml").read_text())["updates"]
        if u.get("directory") == "/design-system"
    )["ignore"]
    assert {"dependency-name": "typescript", "update-types": ["version-update:semver-major"]} in ignores
