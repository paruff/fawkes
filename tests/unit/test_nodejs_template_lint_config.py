"""The nodejs-service skeleton lints with the ESLint version it pins (#2992).

The first PipelineRun of paruff/nodejs-fawkes-path failed in lint-and-test-nodejs: ESLint 9 reads
only eslint.config.*, and the skeleton shipped a legacy .eslintrc.js.
"""

import json
from pathlib import Path

SKELETON = Path(__file__).resolve().parents[2] / "templates" / "nodejs-service" / "skeleton"


def test_eslint_9_finds_a_flat_config() -> None:
    eslint = json.loads((SKELETON / "package.json").read_text())["devDependencies"]["eslint"]
    assert eslint.lstrip("^~").split(".")[0] == "9", f"revisit this test and the config format for eslint {eslint}"
    assert (SKELETON / "eslint.config.js").is_file(), "ESLint 9 only reads eslint.config.js"


def test_the_legacy_config_is_gone() -> None:
    assert not (SKELETON / ".eslintrc.js").exists(), "ESLint 9 ignores .eslintrc.js; keep one config"
