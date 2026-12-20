"""The PR preview Task pulls a kubectl image that still exists (#2385).

Bitnami removed its versioned tags from Docker Hub, so `docker.io/bitnami/kubectl:1.31.2`
no longer pulls on a node that has not cached it. The Task uses the same pinned
`alpine/k8s` image as the other Tekton kubectl steps, running as a non-root user.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TASK_FILE = ROOT / "platform" / "apps" / "tekton" / "pr-preview-environment-task.yaml"
PRUNE_FILE = ROOT / "platform" / "apps" / "tekton" / "prune-runs.yaml"


def _kubectl_steps():
    steps = []
    for doc in yaml.safe_load_all(TASK_FILE.read_text()):
        if doc and doc.get("kind") == "Task":
            steps += [s for s in doc["spec"]["steps"] if "kubectl" in s.get("script", "")]
    return steps


def _prune_image():
    text = PRUNE_FILE.read_text()
    return next(line.split("image:", 1)[1].strip() for line in text.splitlines() if "alpine/k8s" in line)


def test_preview_task_has_kubectl_steps():
    assert len(_kubectl_steps()) >= 2


def test_preview_task_uses_no_bitnami_kubectl_image():
    images = [s["image"] for s in _kubectl_steps()]
    assert not [i for i in images if "bitnami/kubectl" in i], images


def test_preview_task_uses_the_pinned_alpine_k8s_image():
    expected = _prune_image()
    assert "@sha256:" in expected
    assert {s["image"] for s in _kubectl_steps()} == {expected}


def test_preview_kubectl_steps_run_as_non_root_with_a_writable_home():
    for step in _kubectl_steps():
        ctx = step.get("securityContext", {})
        assert ctx.get("runAsNonRoot") is True, step["name"]
        assert ctx.get("runAsUser") == 65532, step["name"]
        env = {e["name"]: e["value"] for e in step.get("env", [])}
        assert env.get("HOME") == "/tmp", step["name"]
