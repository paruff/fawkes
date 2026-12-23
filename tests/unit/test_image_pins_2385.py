"""The last image pins of #2385 agree with the rest of the stack.

- The Node.js service template tests on the same Node release as the golden path.
- The DAST task runs the ZAP release the version inventory records as latest stable.
- The bootstrap reconcile CronJob uses the digest-pinned `alpine/k8s` image the Tekton
  kubectl steps use: Bitnami's versioned kubectl tags are gone from Docker Hub.
"""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
NODE_TEMPLATE = ROOT / "templates" / "nodejs-service" / "skeleton" / "tekton-pipeline.yaml"
GOLDEN_PATH = ROOT / "platform" / "apps" / "tekton" / "golden-path-pipeline.yaml"
DAST_TASK = ROOT / "platform" / "apps" / "tekton" / "dast-baseline-scan-task.yaml"
INVENTORY = ROOT / "docs" / "ai-sdlc" / "version-currency" / "inventory.md"
RECONCILE_JOB = ROOT / "platform" / "bootstrap" / "reconcile-bootstrap-job.yaml"
PRUNE_FILE = ROOT / "platform" / "apps" / "tekton" / "prune-runs.yaml"

NODE_IMAGE = re.compile(r"^\s*image:\s*docker\.io/library/node:(\d+\.\d+\.\d+)-\w+\s*$", re.MULTILINE)


def test_node_template_uses_the_golden_path_node_release() -> None:
    # The template holds `${{ values.* }}` placeholders, so read images as text, not YAML.
    template = NODE_IMAGE.findall(NODE_TEMPLATE.read_text())
    golden = set(NODE_IMAGE.findall(GOLDEN_PATH.read_text()))
    assert template, "the Node.js template runs no node image"
    assert len(golden) == 1, golden
    assert set(template) == golden


NODE_TAG = re.compile(r"^\s*image:\s*docker\.io/library/node:(\S+)\s*$", re.MULTILINE)


# The owner asked for the latest stable images with the fewest critical and high CVEs (#2385). Trivy 0.77.0 on
# 23 Dec 2026: node:24.22.3-alpine had 0 critical and 13 high OS findings; -slim (Debian 12) had 1 critical
# (zlib, no fix) and 29 high; -trixie-slim 61 high. The 30 high in npm's bundled packages are the same in all three.
def test_node_template_uses_the_golden_paths_alpine_variant() -> None:
    template = set(NODE_TAG.findall(NODE_TEMPLATE.read_text()))
    assert template == set(NODE_TAG.findall(GOLDEN_PATH.read_text()))
    assert all(tag.endswith("-alpine") for tag in template), template


def test_dast_task_runs_the_latest_zap_release_in_the_inventory() -> None:
    (row,) = [line for line in INVENTORY.read_text().splitlines() if line.startswith("| ZAP |")]
    match = re.search(r"v?(\d+\.\d+\.\d+)", row.split("|")[4])
    assert match, row
    latest = match.group(1)
    images = re.findall(r"^\s*image:\s*(\S*zaproxy\S*)\s*$", DAST_TASK.read_text(), re.MULTILINE)
    assert images == [f"ghcr.io/zaproxy/zaproxy:{latest}"]


def _reconcile_container() -> dict:
    cron = next(d for d in yaml.safe_load_all(RECONCILE_JOB.read_text()) if d and d["kind"] == "CronJob")
    return cron["spec"]["jobTemplate"]["spec"]["template"]["spec"]


def test_reconcile_job_uses_the_pinned_alpine_k8s_image() -> None:
    expected = next(
        line.split("image:", 1)[1].strip() for line in PRUNE_FILE.read_text().splitlines() if "alpine/k8s" in line
    )
    assert "@sha256:" in expected
    pod = _reconcile_container()
    (container,) = pod["containers"]
    assert container["image"] == expected
    assert "bitnami" not in RECONCILE_JOB.read_text()


def test_reconcile_job_keeps_its_non_root_read_only_shell() -> None:
    pod = _reconcile_container()
    (container,) = pod["containers"]
    assert pod["securityContext"]["runAsUser"] == 1001
    assert container["securityContext"]["readOnlyRootFilesystem"] is True
    # alpine/k8s installs bash (apk add ... bash); the script uses [[ ]] and pipefail.
    assert container["command"][0] == "/bin/bash"
